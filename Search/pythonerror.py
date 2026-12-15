
from langchain_core.documents import Document
from langchain_community.retrievers import BM25Retriever
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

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
vector_retriever = vectorstore.as_retriever(
    search_kwargs={"k": 2}
)

# 5. Create BM25 retriever
bm25_retriever = BM25Retriever.from_documents(documents)
bm25_retriever.k = 2

# 6. Search one error
query = "What is ERR002 ModuleNotFoundError"

# 7. Retrieve results
vector_results = vector_retriever.invoke(query)
bm25_results = bm25_retriever.invoke(query)

# 8. Display results
print("\nSEARCH QUERY:", query)

print("\nVECTOR SEARCH RESULTS")
for doc in vector_results:
    print(doc.page_content)

print("\nBM25 SEARCH RESULTS")
for doc in bm25_results:
    print(doc.page_content)
