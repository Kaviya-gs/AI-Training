import pytest
import time

from rag_app import get_rag_response

def test_rag_response_time():

    question = "What is Retrieval Augmented Generation?"

    start_time = time.perf_counter()

    response = get_rag_response(question)

    end_time = time.perf_counter()

    execution_time = end_time - start_time

    print("RAG Response:", response["answer"])
    print("Execution Time:", execution_time, "seconds")

    assert response["answer"] != ""

    assert execution_time <= 5, (
        f"RAG response took {execution_time:.2f} seconds. "
        "Expected response within 5 seconds."
    )