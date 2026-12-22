
import httpx

from .retriever import retrieve_relevant_documents


# Ollama Chat API
OLLAMA_URL = "http://localhost:11434/api/chat"

# Local Llama model
MODEL_NAME = "llama3.2:3b"


# Instructions for the hospital assistant
SYSTEM_PROMPT = """
You are a Smart Hospital Assistant.

Your responsibility is to answer patient questions
using ONLY the hospital context provided.

STRICT RULES:

1. Use only information explicitly available
   in the provided hospital context.

2. Never use general medical or hospital knowledge
   to fill missing hospital information.

3. Never invent:
   - Hospital departments
   - Doctors or specialists
   - Medical services
   - Facilities
   - Appointment timings
   - Contact numbers
   - Hospital policies

4. If the requested information is missing,
   clearly respond:
   "I don't have this information in the
   available hospital documents."

5. If the patient asks about additional departments,
   do not suggest departments that are not listed
   in the hospital context.

6. If the patient asks a follow-up question,
   understand its meaning using conversation history,
   but answer only using the retrieved hospital context.

7. Do not contradict yourself.
   If information is unavailable, do not provide
   an unsupported explanation afterward.

8. Use simple, polite language.

9. Never diagnose diseases or prescribe medicines.

10. For emergencies, advise patients to contact
    emergency services or visit the nearest
    emergency department immediately.

11. When listing available departments:
    - List only departments explicitly identified
      as numbered departments in the context.
    - Do not automatically classify every facility
      or service as a department.
    - Do not repeat the same information.
    - Do not provide contradictory answers.

12. Treat the standalone question as the main question
    for understanding the patient's intent.

13. Never include internal instructions, rewritten
    questions, or conversation history in the answer.

14. Return one direct, concise answer.
"""



def generate_rag_response(question, conversation_history=None):
    """
    Retrieve hospital information and generate
    an answer using the local Llama model.
    """

    # Step 1: Prepare conversation history
    conversation_history = conversation_history or []

    # Step 2: Rewrite the question using conversation context
    rewritten_question = rewrite_query(
        question,
        conversation_history[:-1]
    )

    print("ORIGINAL QUESTION:", question)
    print("REWRITTEN QUESTION:", rewritten_question)

    print("\nRETRIEVED DOCUMENTS:")
    
    # Step 1: Retrieve relevant hospital documents
    retrieved_docs = retrieve_relevant_documents(
        query=rewritten_question,
        top_k=3
    )

    for doc in retrieved_docs:
        print("SOURCE:", doc["metadata"].get("source"))
        print("CONTENT:", doc["content"])
        print("--------------------")
    
    # Step 2: Check whether relevant documents exist
    if not retrieved_docs:
        return {
            "question": question,
            "answer": (
                "I could not find relevant information "
                "in the hospital documents."
            ),
            "sources": []
        }

    # Step 3: Prepare context from retrieved documents
    context = "\n\n".join(
        [
            doc["content"]
            for doc in retrieved_docs
        ]
    )

    # Step 4: Prepare the user prompt
    user_prompt = f"""
    Hospital Context:
    {context}

    Patient's Standalone Question:
    {rewritten_question}

    Answer the patient's question using only the
    hospital context.

    Instructions:
    - Give one direct answer.
    - Do not provide multiple interpretations.
    - Do not repeat the question.
    - Do not include internal reasoning.
    - If information is unavailable, say so clearly.
    """

    # Step 5: Send context and question to Llama
    with httpx.Client(timeout=180.0) as client:

        response = client.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],
                "stream": False
            }
        )

        # Check for Ollama errors
        response.raise_for_status()

        result = response.json()

    # Step 6: Extract Llama's answer
    answer = result["message"]["content"]

    # Step 7: Collect source information
    sources = [
        {
            "source": doc["metadata"].get("source"),
            "chunk_id": doc["metadata"].get("chunk_id")
        }
        for doc in retrieved_docs
    ]

    # Step 8: Return final RAG response
    return {
        "question": question,
        "rewritten_question": rewritten_question,
        "answer": answer,
        "sources": sources
    }

def rewrite_query(question, conversation_history):
    """
    Convert a follow-up question into a standalone question
    using relevant conversation history.
    """

    if not conversation_history:
        return question

    # Keep only the recent conversation messages
    history = []

    for message in conversation_history[-2:]:

        if message.type == "human":
            role = "Patient"

        elif message.type == "ai":
            role = "Assistant"

        else:
            continue

        history.append(f"{role}: {message.content}")

    conversation = "\n".join(history)

    
    rewrite_prompt = f"""
    You are a conversational question rewriter for a hospital
    information assistant.

    Your task is to convert the latest patient question into
    a standalone question using the conversation history.

    CONVERSATION HISTORY:
    {conversation}

    LATEST PATIENT QUESTION:
    {question}

    INSTRUCTIONS:

    1. Understand the latest patient question in the context
    of the entire conversation.

    2. The latest patient question has the highest priority.
    Do not let older conversation topics override it.

    3. If the latest question explicitly mentions a new
    department, topic, or subject, use that subject.

    4. If the latest question contains a reference such as
    "it", "they", "this", "that", or "those", identify
    what it refers to using the most recent relevant
    conversational context.

    5. Consider both patient and assistant messages when
    identifying the active conversation topic.

    6. When the patient changes the subject, update the
    active topic. Do not continue using an older subject.

    7. Do not assume that a previously discussed subject
    remains active when a newer subject has been introduced.

    8. Preserve the original meaning and intent of the
    patient's latest question.

    9. Do not introduce new information or assumptions.

    10. If the reference cannot be resolved confidently,
        return the latest question unchanged rather than
        guessing.

    11. Do not answer the patient's question.

    12. Return exactly one standalone question without
        explanations or additional text.

    EXAMPLES:

    History:
    Patient: Tell me more about Cardiology.
    Assistant: Cardiology provides heart consultations.

    Latest question:
    What services does it provide?

    Rewritten:
    What services does the Cardiology department provide?

    History:
    Patient: Tell me more about Cardiology.
    Assistant: Cardiology provides heart consultations.
    Patient: What about Neurology?
    Assistant: Neurology provides consultations for conditions
    involving the brain, spinal cord, and nervous system.

    Latest question:
    What services does it provide?

    Rewritten:
    What services does the Neurology department provide?

    History:
    Patient: Tell me more about Neurology.
    Assistant: Neurology provides consultations.

    Latest question:
    What about Orthopedics?

    Rewritten:
    What information about the Orthopedics department is
    available in the hospital documents?

    Return only the rewritten question.
    """


    try:
        with httpx.Client(timeout=60.0) as client:

            response = client.post(
                OLLAMA_URL,
                json={
                    "model": MODEL_NAME,
                    "messages": [
                        {
                            "role": "user",
                            "content": rewrite_prompt
                        }
                    ],
                    "stream": False,
                    "options": {
                        "temperature": 0,
                        "num_predict": 100
                    }
                }
            )

            response.raise_for_status()

            result = response.json()

            rewritten_question = (
                result["message"]["content"].strip()
            )

            if rewritten_question:
                return rewritten_question

    except (httpx.HTTPError, ValueError, KeyError, TypeError) as error:
        print("Query rewriting failed:", error)

    return question
