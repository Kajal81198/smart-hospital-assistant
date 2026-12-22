from typing import Annotated, TypedDict
#Annotated - Allows us to attach additional behavior to a type

from langchain_core.messages import AnyMessage
#Here, we'll tell LangGraph how to update the messages list.
# Represents different message types, including:
# - HumanMessage – user's message.
# - AIMessage – assistant's response.
# - SystemMessage – system instructions.

from langgraph.graph.message import add_messages
# This is a LangGraph reducer.
# Normally, when a state field gets updated, its existing value can be replaced.
# But add_messages tells LangGraph to merge new messages into the existing message history.

class HospitalState(TypedDict):

    question: str

    intent: str

    response: str

    messages: Annotated[list[AnyMessage], add_messages]

# 1. TypedDict: Defines the structure of a Python dictionary.
# 2. HospitalState: Defines the shared state of our hospital workflow.
# 3. question: Stores what the patient asks.
# 4. intent: Stores the detected intent.
# 5. response: Stores the final response.

# For example, our state might look like
# {
#     "question": "I want to book an appointment",
#     "intent": "appointment",
#     "response": ""
# }