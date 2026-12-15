
import os
import uuid

import ollama
import chromadb

from pypdf import PdfReader
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from pydantic import BaseModel


# ==========================================
# 1. INITIALIZE FASTAPI
# ==========================================

app = FastAPI(
    title="Department Based RAG Application",
    description="RAG with Metadata Filtering using Ollama and ChromaDB",
    version="1.0"
)


# ==========================================
# 2. OLLAMA MODELS
# ==========================================

LLM_MODEL = "llama3.2:3b"
EMBED_MODEL = "nomic-embed-text"


# ==========================================
# 3. DEPARTMENTS
# ==========================================

DEPARTMENTS = [
    "HR",
    "Finance",
    "Marketing",
    "Technical"
]


# ==========================================
# 4. INITIALIZE CHROMADB
# ==========================================

client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = client.get_or_create_collection(
    name="department_documents"
)


# ==========================================
# 5. TEXT CHUNKING
# ==========================================

def create_chunks(text, chunk_size=500, overlap=100):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# ==========================================
# 6. GENERATE EMBEDDINGS
# ==========================================

def generate_embeddings(texts):

    response = ollama.embed(
        model=EMBED_MODEL,
        input=texts
    )

    return response["embeddings"]


# ==========================================
# 7. PROCESS PDF AND STORE IN CHROMADB
# ==========================================

def ingest_pdf(pdf_file, filename, department):

    reader = PdfReader(pdf_file)

    all_chunks = []
    all_metadatas = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        if not text or not text.strip():
            continue

        chunks = create_chunks(text)

        for chunk in chunks:

            all_chunks.append(chunk)

            all_metadatas.append({
                "department": department,
                "filename": filename,
                "page_number": page_number
            })

    if not all_chunks:
        raise ValueError("No extractable text found in PDF.")

    embeddings = generate_embeddings(all_chunks)

    ids = [
        str(uuid.uuid4())
        for _ in all_chunks
    ]

    collection.add(
        ids=ids,
        documents=all_chunks,
        embeddings=embeddings,
        metadatas=all_metadatas
    )

    return len(all_chunks)


# ==========================================
# 8. RETRIEVE DOCUMENTS USING METADATA
# ==========================================

def retrieve_documents(question, department):

    department_filter = {
        "department": department
    }

    total = collection.count(
        where=department_filter
    )

    if total == 0:

        raise ValueError(
            f"No documents found for {department} department."
        )

    query_embedding = generate_embeddings(
        [question]
    )[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(3, total),
        where=department_filter
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    return documents, metadatas


# ==========================================
# 9. GENERATE ANSWER USING OLLAMA
# ==========================================

def generate_answer(question, department):

    documents, metadatas = retrieve_documents(
        question,
        department
    )

    context = "\n\n".join(documents)

    prompt = f"""
You are a departmental knowledge assistant.

Answer the question using only the provided context.

The employee belongs to the {department} department.

Do not use information from other departments.

If the answer is not available,
say "Information not found in {department} documents."

Context:
{context}

Question:
{question}

Answer:
"""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"], metadatas


# ==========================================
# 10. PYDANTIC REQUEST MODEL
# ==========================================

class DepartmentSearchRequest(BaseModel):

    question: str
    department: str


# ==========================================
# 11. HOME ENDPOINT
# ==========================================

@app.get("/")

def home():

    return {
        "message": "Welcome to Department Based RAG Application",
        "departments": DEPARTMENTS,
        "embedding_model": EMBED_MODEL,
        "llm_model": LLM_MODEL
    }


# ==========================================
# 12. MULTIPLE PDF UPLOAD ENDPOINT
# ==========================================

@app.post("/upload")

async def upload_pdf(
    department: str = Form(...),
    files: list[UploadFile] = File(...)
):

    department = department.strip().capitalize()

    if department not in DEPARTMENTS:

        raise HTTPException(
            status_code=400,
            detail="Invalid department."
        )

    upload_results = []

    for file in files:

        try:

            if not file.filename or not file.filename.lower().endswith(".pdf"):

                raise ValueError("Only PDF files are supported.")

            count = ingest_pdf(
                file.file,
                file.filename,
                department
            )

            upload_results.append({
                "filename": file.filename,
                "department": department,
                "chunks_created": count,
                "status": "Success"
            })

        except Exception as e:

            upload_results.append({
                "filename": file.filename,
                "status": "Failed",
                "error": str(e)
            })

        finally:

            await file.close()

    return {
        "message": "PDF upload processing completed",
        "department": department,
        "files": upload_results
    }


# ==========================================
# 13. DEPARTMENT SEARCH ENDPOINT
# ==========================================

@app.post("/department-search")

def department_search(request: DepartmentSearchRequest):

    department = request.department.strip().capitalize()

    if department not in DEPARTMENTS:

        raise HTTPException(
            status_code=400,
            detail="Invalid department."
        )

    if not request.question.strip():

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:

        answer, metadatas = generate_answer(
            request.question,
            department
        )

        sources = [
            {
                "filename": metadata["filename"],
                "department": metadata["department"],
                "page_number": metadata["page_number"]
            }
            for metadata in metadatas
        ]

        return {
            "question": request.question,
            "department": department,
            "answer": answer,
            "retrieved_sources": sources
        }

    except ValueError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
