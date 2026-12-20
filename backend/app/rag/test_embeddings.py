
from backend.app.rag.document_loader import load_hospital_documents
from backend.app.rag.text_splitter import split_documents
from backend.app.rag.embeddings import generate_embeddings


# Step 1: Load hospital documents
documents = load_hospital_documents()

# Step 2: Split documents into chunks
chunks = split_documents(documents)

# Step 3: Extract chunk text
texts = [chunk["content"] for chunk in chunks]

# Step 4: Generate embeddings
embeddings = generate_embeddings(texts)

# Step 5: Display results
print("Total chunks:", len(chunks))

print("Total embeddings generated:", len(embeddings))

for index, embedding in enumerate(embeddings):

    print("\n---------------------------")

    print("Chunk ID:", chunks[index]["chunk_id"])

    print("Source:", chunks[index]["source"])

    print("Embedding dimensions:", len(embedding))

    print("First 10 vector values:", embedding[:10])
