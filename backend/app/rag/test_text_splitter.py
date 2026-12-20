
from backend.app.rag.document_loader import load_hospital_documents
from backend.app.rag.text_splitter import split_documents


# Load hospital documents
documents = load_hospital_documents()

# Split documents into chunks
chunks = split_documents(documents)

# Display results
print("Total documents:", len(documents))

print("Total chunks:", len(chunks))

for chunk in chunks:

    print("\n------------------------")

    print("Source:", chunk["source"])

    print("Chunk ID:", chunk["chunk_id"])

    print("Content:", chunk["content"])
