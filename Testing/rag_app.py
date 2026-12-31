import time

def get_rag_response(question):
    start_time = time.perf_counter()

  
    documents = [
        "RAG combines document retrieval with language generation.",
        "Vector databases store document embeddings."
    ]

    
    answer = (
        "RAG retrieves relevant documents and uses "
        "a language model to generate an answer."
    )

    end_time = time.perf_counter()

    execution_time = end_time - start_time

    return {
        "question": question,
        "answer": answer,
        "execution_time": execution_time
    }