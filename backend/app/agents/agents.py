
from langchain_core.messages import AIMessage

from app.rag.rag_pipeline import generate_rag_response
from app.agents.state import HospitalState


def general_agent(state: HospitalState):
    question = state["question"].lower().strip()

    greetings = ["hello", "hi", "hey", "good morning", "good afternoon"]

    if question in greetings:
        return {
            "response": "Hello! Welcome to the hospital. How can I help you today?"
        }

    result = generate_rag_response(state["question"])

    return {
        "response": result["answer"]
    }

def hospital_info_agent(state: HospitalState):

    print("HOSPITAL INFO AGENT CALLED")

    question = state["question"]
    messages = state.get("messages", [])

    print("CURRENT QUESTION:", question)
    print("TOTAL HISTORY MESSAGES:", len(messages))

    for message in messages:
        print(
            "HISTORY:",
            message.type,
            message.content
        )

    result = generate_rag_response(
        question=question,
        conversation_history=messages
    )

    response = result["answer"]

    print("RAG RESULT:", result)

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }


def appointment_agent(state: HospitalState):

    response = (
        "I can help you with your appointment request. "
        "Appointment booking is currently being configured. "
        "Please try again later."
    )

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }


def emergency_agent(state: HospitalState):

    response = (
        "This may be a medical emergency. "
        "Please contact local emergency services "
        "or visit the nearest emergency department immediately. "
        "Do not wait for an online response."
    )

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }


def unknown_agent(state: HospitalState):

    response = (
        "I'm here to help with hospital-related questions. "
        "I couldn't understand your request. "
        "Could you please explain how I can help you?"
    )

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }
