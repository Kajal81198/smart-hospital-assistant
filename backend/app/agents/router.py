# from app.agents.state import HospitalState


# def classify_intent(state: HospitalState):

#     question = state["question"].lower()

#     if any(word in question for word in [
#         "chest pain",
#         "difficulty breathing",
#         "unconscious",
#         "severe bleeding"
#     ]):
#         intent = "emergency"

#     elif any(word in question for word in [
#         "book",
#         "appointment",
#         "schedule"
#     ]):
#         intent = "appointment"

#     else:
#         intent = "hospital_info"

#     return {
#         "intent": intent
#     }

''' this pervious one needs to update because its uses keyword matching.We want the router to understand the meaning of the question, not just search for particular words.The important difference:
- Old router: matches words.
- New router: uses an LLM to understand intent. '''


import json
import httpx
import re

from app.agents.state import HospitalState
from app.agents.safety import check_emergency


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:3b"


def classify_intent(state: HospitalState):

    question = state["question"]

    # Step 1: Safety check
    if check_emergency(question):
        return {
            "intent": "emergency"
        }
   
   # Step 2: Get previous conversation messages
    conversation_history = state.get("messages", [])

    # The latest message is already the current user question.
    # Exclude it here because we will append it separately.
    previous_messages = conversation_history[:-1]

    # Step 3: Convert LangChain messages into Ollama format
    messages = []

    for message in previous_messages[-10:]:

        if message.type == "human":
            role = "user"

        elif message.type == "ai":
            role = "assistant"

        else:
            continue

        messages.append({
            "role": role,
            "content": str(message.content)
        })

    # 4. Prepare instructions for the LLM
    # system_prompt = """
    # You are an intent classification assistant for a hospital.

    # Classify the patient's question into exactly one of these categories:

    # 1. emergency
    #    The patient describes potentially life-threatening symptoms,
    #    such as severe chest pain, difficulty breathing, unconsciousness,
    #    severe bleeding, or other serious or rapidly worsening symptoms.

    # 2. appointment
    #    The patient wants to book, schedule, reschedule,
    #    or cancel a doctor appointment.

    # 3. hospital_info
    #    The patient asks about hospital departments,
    #    doctors, services, facilities, timings, or general information.

    # Safety rules:
    # - If the question describes a possible medical emergency,
    #   choose emergency.
    # - Do not diagnose the patient.
    # - Return only valid JSON.
    # - Do not include explanations outside JSON.

    # Required JSON format:
    # {
    #     "intent": "hospital_info"
    # }
    # """


    system_prompt = """
    You are an intent classification assistant for a hospital.

    Classify the patient's latest question into exactly one of these categories:

    1. emergency
    The patient describes potentially life-threatening symptoms,
    such as severe chest pain, difficulty breathing, unconsciousness,
    severe bleeding, or other serious or rapidly worsening symptoms.

    2. appointment
    The patient wants to perform an appointment-related action:
    - Book an appointment.
    - Schedule an appointment.
    - Reschedule an existing appointment.
    - Cancel an appointment.
    - Check appointment availability or request a booking.

    3. hospital_info
    The patient asks for information or explanations about:
    - Hospital departments, doctors, services, and facilities.
    - Hospital timings and general information.
    - Appointment booking procedures.
    - Information required to book an appointment.
    - Appointment policies and processes.
    
    Important: Asking how appointments work is hospital_info,
    not appointment.

    4. unknown
    The question is unrelated to hospital services or cannot
    be classified confidently.

    Classification examples:

    Question: Which departments are available?
    Intent: hospital_info

    Question: What about appointment information?
    Intent: hospital_info

    Question: What information is required to book an appointment?
    Intent: hospital_info

    Question: How does the appointment process work?
    Intent: hospital_info

    Question: I want to book an appointment.
    Intent: appointment

    Question: Can I schedule an appointment for tomorrow?
    Intent: appointment

    Question: I need to reschedule my appointment.
    Intent: appointment

    Question: Please cancel my appointment.
    Intent: appointment

    Question: I am having severe chest pain.
    Intent: emergency

    Question: Tell me a joke.
    Intent: unknown

    Conversation context rules:
    - Use previous messages to understand follow-up questions.
    - Classify the latest patient question, not the previous question.
    - Understand the meaning of the question, not just individual keywords.
    - Do not classify a question as appointment just because it
    contains the word "appointment".

    Safety rules:
    - If the latest question describes a possible medical emergency,
    choose emergency.
    - Do not diagnose the patient.
    - Return only valid JSON.
    - Do not include explanations outside JSON.

    Required JSON format:
    {
        "intent": "hospital_info"
    }
    """

    # 5. Prepare the messages
    messages_for_llm = [
        {
            "role": "system",
            "content": system_prompt
        },
        *messages,
        {
            "role": "user",
            "content": question
        }
    ]

    print("messages_for_llm", messages_for_llm)
    # 6. Send the question to Ollama
    try:
        with httpx.Client(timeout=60.0) as client:

            response = client.post(
                OLLAMA_URL,
                json={
                    "model": MODEL_NAME,
                    "messages": messages_for_llm,
                    "stream": False,
                    "format": "json",
                    "options": {
                        "temperature": 0
                    }
                }
            )

            response.raise_for_status()

            result = response.json()

            # 7. Extract and parse the LLM output
            llm_response = result["message"]["content"]

            classification = json.loads(llm_response)

            intent = classification.get("intent")

            # 8. Validate the returned intent
            allowed_intents = [
                "emergency",
                "appointment",
                "hospital_info",
                "unknown"
            ]

            if intent not in allowed_intents:
                intent = "unknown"

    except (httpx.HTTPError, ValueError, KeyError, TypeError) as error:

        print("Intent classification failed:", error)

        intent = "unknown"

    print("CLASSIFIED INTENT:", intent)

    return {
        "intent": intent
    }
