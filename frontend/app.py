import streamlit as st

from config import APP_NAME
from services.api_client import HospitalAPI

import uuid

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = str(uuid.uuid4())

# Page configuration
st.set_page_config(
    page_title=APP_NAME,
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize API
api = HospitalAPI()

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "use_rag" not in st.session_state:
    st.session_state.use_rag = True


# Dashboard heading
st.title("🏥 Smart Hospital Assistant")

st.write(
    "Your intelligent hospital information assistant."
)

# Backend status
health = api.health_check()

if "error" in health:
    st.error("Backend is not connected.")
else:
    st.success("Backend connected successfully!")


# Chat mode
st.subheader("Assistant Settings")

st.session_state.use_rag = st.toggle(
    "Enable Hospital Knowledge (RAG)",
    value=st.session_state.use_rag
)


# Display previous messages
st.subheader("Chat Assistant")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
question = st.chat_input(
    "Ask something about the hospital..."
)

if question:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Get AI response
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            response = api.ask_question(
                question,
                conversation_id=st.session_state.conversation_id,
                use_rag=st.session_state.use_rag
            )

            if "error" in response:
                answer = "Something went wrong: " + response["error"]
            else:
                answer = response.get(
                    "answer",
                    "No response received."
                )

            st.markdown(answer)

    # Save response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })