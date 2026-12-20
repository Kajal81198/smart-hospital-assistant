
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents):

    # Configure the recursive text splitter
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    all_chunks = []

    for document in documents:

        # Extract document content
        text = document["content"]

        # Split the document
        chunks = splitter.split_text(text)

        print(chunks, "chunks")

        # Preserve document information , enumerate is just like map provide both index and data 
        for index, chunk in enumerate(chunks):

            all_chunks.append({
                "content": chunk,
                "source": document["source"],
                "chunk_id": index
            })

    return all_chunks
