"""Python provides a built-in library called pathlib.
It helps us work with file and folder paths.
We could write paths as normal strings:
folder = "data/hospital-document"
But Path provides useful operations for working with files and directories.
for example: 
folder.exists()
folder.iterdir()
folder / "hospital_info.txt
Path helps Python understand and work with file and folder locations
"""
from pathlib import Path


'''Python cannot directly read the contents of a PDF like a normal TXT file.
So we use the pypdf library.
PdfReader helps us extract text from PDF files
'''
from pypdf import PdfReader

# Locate hospital documents folder
PROJECT_ROOT = Path(__file__).resolve().parents[3]

print(PROJECT_ROOT, "PROJECT_ROOT")

DOCUMENT_FOLDER = PROJECT_ROOT / "data" / "hospital_documents"

print(DOCUMENT_FOLDER, "DOCUMENT_FOLDER")

def load_txt(file_path: Path):
    """Read text from a TXT file."""

    return file_path.read_text(encoding="utf-8")

def load_pdf(file_path: Path):
    """Extract text from a PDF file."""

    reader = PdfReader(str(file_path))

    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


def load_hospital_documents():
    """Load all supported hospital documents."""

    documents = []

    for file_path in DOCUMENT_FOLDER.iterdir():

        if file_path.suffix.lower() == ".txt":
            content = load_txt(file_path)

        elif file_path.suffix.lower() == ".pdf":
            content = load_pdf(file_path)

        else:
            continue

        documents.append({
            "content": content,
            "source": file_path.name
        })

    return documents