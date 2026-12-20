
from backend.app.rag.document_loader import load_hospital_documents
from backend.app.rag.text_splitter import split_documents
from backend.app.rag.embeddings import generate_embeddings
from backend.app.rag.vector_store import store_embeddings


# Step 1: Load hospital documents
documents = load_hospital_documents()

# Step 2: Split documents into chunks
chunks = split_documents(documents)

# Step 3: Extract text from chunks
texts = [chunk["content"] for chunk in chunks]

# Step 4: Generate embeddings
embeddings = generate_embeddings(texts)

# Step 5: Store everything in ChromaDB
total_records = store_embeddings(chunks, embeddings)


# Display results
print("\nChromaDB storage completed!")

print("Total documents:", len(documents))

print("Total chunks:", len(chunks))

print("Total embeddings:", len(embeddings))

print("Total records in ChromaDB:", total_records)
