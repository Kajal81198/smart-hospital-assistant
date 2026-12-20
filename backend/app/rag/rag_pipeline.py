
import httpx

from .retriever import retrieve_relevant_documents


# Ollama Chat API
OLLAMA_URL = "http://localhost:11434/api/chat"

# Local Llama model
MODEL_NAME = "llama3.2:1b"


# Instructions for the hospital assistant
SYSTEM_PROMPT = """
You are a helpful Smart Hospital Assistant.

Your job is to answer patient questions using the
provided hospital context.

Rules:
1. Use simple and polite language.
2. Answer using only the provided hospital context.
3. Do not invent hospital information.
4. If the answer is not available in the context,
   clearly say that you do not have this information.
5. Do not diagnose medical conditions.
6. Do not prescribe medicines.
7. For medical emergencies, advise the patient to
   contact emergency services or visit the nearest
   emergency department immediately.
"""


def generate_rag_response(question):
    """
    Retrieve hospital information and generate
    an answer using the local Llama model.
    """

    # Step 1: Retrieve relevant hospital documents
    retrieved_docs = retrieve_relevant_documents(
        query=question,
        top_k=3
    )

    # Step 2: Check whether relevant documents exist
    if not retrieved_docs:
        return {
            "question": question,
            "answer": (
                "I could not find relevant information "
                "in the hospital documents."
            ),
            "sources": []
        }

    # Step 3: Prepare context from retrieved documents
    context = "\n\n".join(
        [
            doc["content"]
            for doc in retrieved_docs
        ]
    )

    # Step 4: Prepare the user prompt
    user_prompt = f"""
    Hospital Context:
    {context}

    Patient Question:
    {question}

    Please answer the patient's question using
    the hospital context provided above.
    """

    # Step 5: Send context and question to Llama
    with httpx.Client(timeout=180.0) as client:

        response = client.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],
                "stream": False
            }
        )

        # Check for Ollama errors
        response.raise_for_status()

        result = response.json()

    # Step 6: Extract Llama's answer
    answer = result["message"]["content"]

    # Step 7: Collect source information
    sources = [
        {
            "source": doc["metadata"].get("source"),
            "chunk_id": doc["metadata"].get("chunk_id")
        }
        for doc in retrieved_docs
    ]

    # Step 8: Return final RAG response
    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }
