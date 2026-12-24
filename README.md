# Smart Hospital Assistant

A learning project that provides a hospital-information chatbot using a Streamlit frontend, a FastAPI backend, LangGraph-based intent routing, Ollama-hosted language models, and ChromaDB for retrieval-augmented generation (RAG).

> **Important:** Smart Care Hospital and the hospital information in this repository are fictional and are included for development/testing only. This project is not a medical device. It does not diagnose conditions, prescribe medicines, or replace professional medical care. In a possible emergency, contact local emergency services or visit the nearest emergency department.

## 1. Features

- Streamlit chat interface with conversation history.
- FastAPI backend with `/`, `/chat`, and `/ask` endpoints.
- LangGraph workflow routes requests to hospital-information, appointment, emergency, or unknown-intent agents.
- Ollama runs the local `llama3.2:3b` chat model.
- RAG uses `nomic-embed-text` embeddings and ChromaDB to retrieve relevant hospital-document chunks.
- Conversation context is checkpointed in memory using LangGraph's `MemorySaver`.

### Current project limitations

- Appointment booking is **not implemented**; the appointment agent returns a setup message.
- Emergency handling is a basic keyword-pattern safety check and a fixed response. It is not clinical triage.
- Conversation memory is in-process memory and is lost when the backend process restarts.
- The repository contains document loading, splitting, embedding, and storage functions, but does not include an automatic indexing command or startup ingestion step. You must index the documents once before using RAG (instructions below).
- The Streamlit toggle selects `/ask` (LangGraph/RAG) or `/chat` (direct Ollama chat). The `/chat` endpoint does not use the RAG knowledge base.

## 2. Project structure

```text
smart-hospital-assistant/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── agents.py          # Specialized agent functions
│   │   │   ├── graph.py           # LangGraph workflow and routing
│   │   │   ├── router.py          # Intent classification using Ollama
│   │   │   ├── safety.py          # Basic emergency keyword patterns
│   │   │   └── state.py           # Shared graph state
│   │   ├── rag/
│   │   │   ├── document_loader.py # Loads .txt and .pdf files
│   │   │   ├── text_splitter.py   # Splits documents into chunks
│   │   │   ├── embeddings.py      # Calls Ollama embedding API
│   │   │   ├── vector_store.py    # Stores vectors in ChromaDB
│   │   │   ├── retriever.py       # Retrieves similar chunks
│   │   │   └── rag_pipeline.py    # Retrieval and answer generation
│   │   └── main.py                # FastAPI application
│   └── test_agent_graph.py
├── data/
│   └── hospital_documents/
│       └── hospital_info.txt      # Example fictional hospital knowledge
├── frontend/
│   ├── app.py                     # Streamlit application
│   ├── config.py                  # Backend URL configuration
│   ├── requirements.txt
│   ├── services/
│   │   └── api_client.py          # Calls the FastAPI backend
│   └── assets/
│       └── style.css
└── docker-compose.yml             # Runs the Ollama service
```

## 3. Prerequisites

Install the following before starting:

- Python 3.10 or newer.
- Git.
- Docker Desktop with Docker Compose **or** Ollama installed locally.
- Enough memory and disk space to run the selected local LLM. The first model download can take time.

Check installations:

```bash
python --version
git --version
docker --version
docker compose version
```

If you use a locally installed Ollama instead of Docker, check:

```bash
ollama --version
```

## 4. Clone the repository

```bash
git clone https://github.com/Kajal81198/smart-hospital-assistant.git
cd smart-hospital-assistant
```

If you are using a fork, replace the repository URL with your fork's URL.

## 5. Start Ollama

### Option A — Docker Compose (repository-supported option)

From the project root, run:

```bash
docker compose up -d
```

This starts the Ollama service and exposes it on `http://localhost:11434`. The Docker volume `ollama_data` keeps downloaded models between container restarts.

Download the models used by this project:

```bash
docker exec -it hospital-ollama ollama pull llama3.2:3b
docker exec -it hospital-ollama ollama pull nomic-embed-text
```

Confirm that Ollama is responding:

```bash
curl http://localhost:11434/api/tags
```

### Option B — Ollama installed on your machine

Start Ollama using your operating system's Ollama application/service, then run:

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

The backend code currently calls `http://localhost:11434`, so Ollama must be reachable at that address. If you change the Ollama host or port, update the `OLLAMA_URL` / `OLLAMA_EMBED_URL` constants in the backend source.

## 6. Create and activate a Python virtual environment

Run these commands from the project root.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

## 7. Install backend dependencies

The repository currently does not contain a backend `requirements.txt`. Install the packages used by the backend with:

```bash
python -m pip install fastapi "uvicorn[standard]" pydantic httpx langgraph langchain-core langchain-text-splitters chromadb pypdf
```

The `uvicorn` package is used to run the FastAPI application. `pypdf` enables PDF ingestion; the included example corpus is a TXT file.

## 8. Index the hospital documents (required for RAG)

**Do this from the project root after Ollama and both models are running.** The RAG retrieval code reads from ChromaDB, but this repository does not automatically populate the collection when the backend starts.

Run:

```bash
python -c "from backend.app.rag.document_loader import load_hospital_documents; from backend.app.rag.text_splitter import split_documents; from backend.app.rag.embeddings import generate_embeddings; from backend.app.rag.vector_store import store_embeddings; docs=load_hospital_documents(); chunks=split_documents(docs); vectors=generate_embeddings([c['content'] for c in chunks]); print('Stored chunks:', store_embeddings(chunks, vectors))"
```

This command:

1. Reads `.txt` and `.pdf` files from `data/hospital_documents/`.
2. Splits their text into chunks (500 characters with 100 characters overlap).
3. Generates embeddings using `nomic-embed-text` through Ollama.
4. Upserts the chunks and metadata into the persistent ChromaDB collection `hospital_knowledge` under `data/chroma_db/`.

When you add or change hospital documents, run the indexing command again.

## 9. Start the FastAPI backend

Open a terminal at the project root, activate the virtual environment, and run:

```bash
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

The backend should now be available at:

- API health check: http://127.0.0.1:8000/
- Interactive API docs: http://127.0.0.1:8000/docs

Expected health-check response:

```json
{
    "message": "Smart Hospital Assistant API is running!"
}
```

Keep this terminal running.

## 10. Install and start the Streamlit frontend

Open a **second terminal** at the project root. Activate the same virtual environment.

Install the frontend packages:

```bash
python -m pip install -r frontend/requirements.txt requests
```

Run Streamlit:

```bash
python -m streamlit run frontend/app.py
```

Open the local URL printed by Streamlit, usually:

http://localhost:8501

The frontend uses `HOSPITAL_API_URL` to find the backend. By default it uses `http://127.0.0.1:8000`, so no environment variable is required for a local run.

To use a different backend URL:

### macOS / Linux

```bash
export HOSPITAL_API_URL="http://127.0.0.1:8000"
python -m streamlit run frontend/app.py
```

### Windows PowerShell

```powershell
$env:HOSPITAL_API_URL = "http://127.0.0.1:8000"
python -m streamlit run frontend/app.py
```

## 11. Run the application — quick checklist

Start the services in this order:

1. Start Ollama (Docker Compose or local Ollama).
2. Pull `llama3.2:3b` and `nomic-embed-text`.
3. Create/activate the Python virtual environment and install dependencies.
4. Run the document-indexing command at least once.
5. Start FastAPI in the first terminal.
6. Start Streamlit in the second terminal.
7. Open http://localhost:8501 and ask a question about the fictional hospital.

## 12. API endpoints

| Method | Endpoint | Purpose                                                 |
| ------ | -------- | ------------------------------------------------------- |
| `GET`  | `/`      | Backend health check                                    |
| `POST` | `/chat`  | Direct chat with the Ollama LLM; does not use RAG       |
| `POST` | `/ask`   | LangGraph intent routing and specialized agent workflow |

Example `/ask` request:

```bash
curl -X POST "http://127.0.0.1:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Which departments are available?",
    "conversation_id": "demo-conversation-1"
  }'
```

Example `/chat` request:

```bash
curl -X POST "http://127.0.0.1:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is cardiology?"
  }'
```

## 13. Add your own hospital documents

1. Add `.txt` or `.pdf` files to `data/hospital_documents/`.
2. Ensure the documents contain only information you are authorized to use.
3. Run the document-indexing command in Section 8 again.
4. Ask questions about the new information through the Streamlit interface.

Do not add real patient records or other sensitive personal/medical information to this learning project.

## 14. Troubleshooting

### Frontend says “Backend is not connected”

- Confirm the FastAPI terminal is still running.
- Open http://127.0.0.1:8000/ directly.
- Confirm `HOSPITAL_API_URL` points to the correct backend address.
- Check that port `8000` is not being used by another process.

### Ollama connection refused / model errors

- Confirm Ollama is running.
- For Docker, check `docker compose ps` and `docker logs hospital-ollama`.
- Confirm both models are installed:

```bash
docker exec -it hospital-ollama ollama list
```

For local Ollama, use:

```bash
ollama list
```

- The backend currently expects Ollama at `http://localhost:11434`.

### RAG says it cannot find hospital information

- Confirm the indexing command in Section 8 completed successfully.
- Confirm `data/chroma_db/` exists and contains the persistent ChromaDB data.
- If you add or update source documents, re-run indexing.
- Confirm the embedding model `nomic-embed-text` is available in Ollama.

### Python import errors when starting FastAPI

Run the Uvicorn command from inside the `backend/` directory exactly as shown in Section 9:

```bash
cd backend
python -m uvicorn app.main:app --reload
```

### Port is already in use

Choose another port, for example:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

If you change the backend port, update `HOSPITAL_API_URL` before starting Streamlit.

## 15. Stopping the services

- Stop FastAPI and Streamlit with `Ctrl + C` in their respective terminals.
- If you started Ollama with Docker Compose, stop the container from the project root:

```bash
docker compose down
```

This keeps the named Docker volume and downloaded models. To remove the downloaded model volume as well (this permanently deletes that Docker volume's contents):

```bash
docker compose down -v
```

---

## Technology stack

- **Frontend:** Streamlit
- **Backend:** Python, FastAPI, Uvicorn
- **Agent orchestration:** LangGraph
- **LLM runtime:** Ollama with `llama3.2:3b`
- **Embeddings:** Ollama with `nomic-embed-text`
- **Vector database:** ChromaDB
- **Document processing:** PyPDF and LangChain text splitters
- **Conversation checkpointing:** LangGraph `MemorySaver` (in-memory)

## Disclaimer

This repository is an educational prototype using fictional hospital information. Do not use it to make medical decisions or handle real patient data. Emergency responses are simple configured messages and are not a substitute for emergency services or professional clinical assessment.

testing Questions

Where is the Cardiology department?
Where can I find the heart department?
What are hospital visiting hours?
