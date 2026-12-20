from fastapi import FastAPI
from pydantic import BaseModel
import httpx
from app.rag.rag_pipeline import generate_rag_response

# Create FastAPI application
app = FastAPI(title="Smart Hospital Assistant")

# Ollama configuration
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:1b"


# Hospital chatbot instructions
SYSTEM_PROMPT = """
You are Smart Hospital Assistant.

You help patients with hospital-related questions.

Available departments:
- Cardiology
- Neurology
- Orthopedics
- Dermatology
- Pediatrics

Rules:
- Respond in simple language.
- Be polite and helpful.
- Never invent hospital information.
- Never diagnose diseases.
- Never prescribe medicines.
- Direct emergencies to emergency services.
"""

# Define the incoming request structure

class ChatRequest(BaseModel):
    question: str

class AskRequest(BaseModel):
    question: str

# Health check endpoint
@app.get("/")
def home():
    return {"message": "Smart Hospital Assistant API is running!"}


# Chat endpoint
@app.post("/chat")
async def chat(request: ChatRequest):
    # Prepare messages for the LLM
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": request.question
        }
    ]

    # Connect to Ollama
    async with httpx.AsyncClient(timeout=180.0) as client:
        response = await client.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": messages,
                "stream": False
            }
        )

        # Raise an error if Ollama returns an unsuccessful status
        response.raise_for_status()

        # Convert JSON response into Python dictionary
        result = response.json()

        # Extract the LLM response
        answer = result["message"]["content"]

    # Return answer to the patient
    return {
        "question": request.question,
        "answer": answer
    }


@app.post("/ask")
def ask_hospital(request: AskRequest):

    result = generate_rag_response(
        request.question
    )

    return result