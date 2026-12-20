
import chromadb

from .embeddings import generate_single_embedding
from .vector_store import CHROMA_DB_PATH, COLLECTION_NAME


def retrieve_relevant_documents(query, top_k=3):
    """
    Retrieve the most relevant document chunks
    from ChromaDB based on the user's question.
    """

    # Validate user question
    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    # Step 1: Generate embedding for user question
    query_embedding = generate_single_embedding(query)

    # Step 2: Connect to existing ChromaDB
    client = chromadb.PersistentClient(
        path=str(CHROMA_DB_PATH)
    )

    # Step 3: Access existing hospital collection
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    # Step 4: Check whether documents exist
    total_documents = collection.count()

    if total_documents == 0:
        return []

    # Step 5: Search for similar document embeddings
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, total_documents),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    # Step 6: Prepare retrieved documents
    retrieved_documents = []

    for i in range(len(results["ids"][0])):

        document = {
            "id": results["ids"][0][i],
            "content": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i],
            "similarity_score": round(
                1 - results["distances"][0][i], 4
            )
        }

        retrieved_documents.append(document)

    # Step 7: Return relevant documents
    return retrieved_documents
