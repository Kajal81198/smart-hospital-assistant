import streamlit as st

# Configure the Streamlit application
st.set_page_config(
    page_title="Smart Hospital Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Application heading
st.title("🏥 Smart Hospital Assistant")

# Application description
st.write(
    "AI-powered hospital knowledge and patient assistance."
)

# Display a welcome message
st.success("Welcome to Smart Hospital Assistant!")

# Dashboard metrics
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="RAG Pipeline",
        value="7 / 7",
        delta="Completed"
    )

with col2:
    st.metric(
        label="Language Model",
        value="Llama 3.2"
    )

with col3:
    st.metric(
        label="Vector Database",
        value="ChromaDB"
    )