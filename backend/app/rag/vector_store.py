
from pathlib import Path
import chromadb


# Find project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# ChromaDB storage location
CHROMA_DB_PATH = PROJECT_ROOT / "data" / "chroma_db"

# Collection name
COLLECTION_NAME = "hospital_knowledge"


def store_embeddings(chunks, embeddings):
    """
    Store document chunks, embeddings and metadata
    inside ChromaDB.
    """

    # Validate input
    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match"
        )

    if not chunks:
        return 0

    # Create persistent ChromaDB client
    client = chromadb.PersistentClient(
        path=str(CHROMA_DB_PATH)
    )

    # Create or access collection
    # - hnsw: Refers to the HNSW (Hierarchical Navigable Small World) algorithm, which ChromaDB uses for approximate nearest-neighbor vector search.
    # - space: Specifies which distance metric should be used.
    # - cosine: Specifies cosine distance.
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "hnsw:space": "cosine"
        }
    )

    # Prepare data for ChromaDB
    ids = []
    texts = []
    metadatas = []

    for chunk in chunks:

        source = chunk["source"]
        chunk_id = chunk["chunk_id"]

        # Create unique ID for each chunk
        ids.append(f"{source}_{chunk_id}")

        # Store original text
        texts.append(chunk["content"])

        # Store metadata
        metadata = {
            key: value
            for key, value in chunk.items()
            if key != "content"
            and isinstance(value, (str, int, float, bool))
        }

        metadatas.append(metadata)

    # Insert or update records
    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    # Return total stored records
    return collection.count()
