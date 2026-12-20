import httpx


# Ollama embedding API
OLLAMA_EMBED_URL = "http://localhost:11434/api/embed"

# Embedding model
EMBEDDING_MODEL = "nomic-embed-text"

def generate_embeddings(texts):
    """
    Convert multiple text chunks into numerical vectors
    using Ollama's embedding model.
    """

    if not texts:
        return []

    # Connect to Ollama
    with httpx.Client(timeout=180.0) as client:

        response = client.post(
            OLLAMA_EMBED_URL,
            json={
                "model": EMBEDDING_MODEL,
                "input": texts
            }
        )

        # Check for API errors
        response.raise_for_status()

        # Extract API response
        result = response.json()

    # Extract generated embeddings
    embeddings = result["embeddings"]

    # Validate embedding count
    if len(embeddings) != len(texts):
        raise ValueError(
            "Number of embeddings does not match number of texts"
        )

    return embeddings


def generate_single_embedding(text):
    """
    Generate an embedding for a single text.
    """

    embeddings = generate_embeddings([text])

    return embeddings[0]