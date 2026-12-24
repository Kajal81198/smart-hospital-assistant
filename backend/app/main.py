from fastapi import FastAPI
from pydantic import BaseModel
import httpx
# from app.rag.rag_pipeline import generate_rag_response
from app.agents.graph import hospital_graph

from langchain_core.messages import HumanMessage

# Create FastAPI application
app = FastAPI(title="Smart Hospital Assistant")

# Ollama configuration
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:3b"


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
    conversation_id: str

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

#  this one is direct call reg
# @app.post("/ask")
# def ask_hospital(request: AskRequest):

#     result = generate_rag_response(
#         request.question
#     )

#     return result


# LangGraph-powered hospital assistant endpoint
@app.post("/ask")
def ask_hospital(request: AskRequest):
    
    #this extremely important for conversation memory
    config = {
        "configurable": {
            "thread_id": request.conversation_id
        }
    }

    # LangGraph uses this ID to retrieve the previous checkpoint associated with that conversation
    print(config, "config")

    #hospital_graph is the compiled LangGraph workflow
    #invoke - Execute this workflow using the supplied initial state.
    result = hospital_graph.invoke(
        {
            "question": request.question,
            "intent": "",
            "response": "",
            "messages": [
                HumanMessage(content=request.question)
            ]
        },
    
        config=config
    )

    # HumanMessage() is a LangChain message object representing a human's message.
    # Why not simply use a string?
    # Because LangChain and LangGraph support different message types, such as:
    # - HumanMessage
    # - AIMessage
    # - SystemMessage
    # These message objects help the system distinguish who said what.
    # next updestand state.py first

    return {
        "conversation_id": request.conversation_id,
        "question": request.question,
        "intent": result["intent"],
        "answer": result["response"]
    }
