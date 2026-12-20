
from .document_loader import load_hospital_documents


documents = load_hospital_documents()

print(f"Total documents loaded: {len(documents)}")

for document in documents:
    print("\nSource:", document["source"])
    print("Content:", document["content"][:300])
