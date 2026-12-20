
from app.rag.retriever import retrieve_relevant_documents


# Ask a question about the hospital
question = "Where is the Cardiology Department located?"

# Retrieve the top 3 relevant document chunks
results = retrieve_relevant_documents(
    query=question,
    top_k=3
)

# Display results
print("\nPatient Question:", question)

print("\nRetrieved Documents:")

if not results:
    print("No documents found in ChromaDB.")

for index, result in enumerate(results, start=1):

    print(f"\nResult {index}")

    print("Document ID:", result["id"])

    print("Content:", result["content"])

    print("Metadata:", result["metadata"])

    print("Similarity Score:", result["similarity_score"])
