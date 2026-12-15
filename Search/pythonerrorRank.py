
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from sentence_transformers import CrossEncoder

# 1. Store 10 Python errors with IDs and solutions
documents = [
    Document(page_content="ERR001 ModuleNotFoundError: No module named numpy. Solution: Install numpy using pip install numpy."),
    Document(page_content="ERR002 ModuleNotFoundError: No module named pandas. Solution: Install pandas using pip install pandas."),
    Document(page_content="ERR003 ImportError: Cannot import name. Solution: Check the imported function name and module."),
    Document(page_content="ERR004 FileNotFoundError: File does not exist. Solution: Check the file path."),
    Document(page_content="ERR005 NameError: Name is not defined. Solution: Define the variable before using it."),
    Document(page_content="ERR006 TypeError: Unsupported operand type. Solution: Check the data types."),
    Document(page_content="ERR007 ZeroDivisionError: Division by zero. Solution: Avoid dividing by zero."),
    Document(page_content="ERR008 IndentationError: Unexpected indentation. Solution: Correct the indentation."),
    Document(page_content="ERR009 SyntaxError: Invalid Python syntax. Solution: Check brackets and colons."),
    Document(page_content="ERR010 AttributeError: Object has no attribute. Solution: Check the object attribute.")
]

# 2. Initialize embeddings
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

# 3. Create vector database
vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embeddings
)

# 4. Create vector retriever
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 2}
)

# 5. Search one error
query = "What is ERR002 ModuleNotFoundError?"

# 6. Retrieve documents
retrieved_docs = retriever.invoke(query)

# 7. Initialize CrossEncoder
reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

# 8. Create query-document pairs
pairs = [
    [query, doc.page_content]
    for doc in retrieved_docs
]

# 9. Calculate reranking scores
scores = reranker.predict(pairs)

# 10. Sort documents based on scores
ranked_results = sorted(
    zip(scores, retrieved_docs),
    key=lambda x: x[0],
    reverse=True
)

# 11. Display final reranked results
print("\nSEARCH QUERY:", query)

print("\nVECTOR SEARCH ")

for rank, (score, doc) in enumerate(ranked_results, start=1):
    print("\nRank:", rank)
    print("Content:", doc.page_content)
    print("Rerank Score:", round(float(score), 4))
