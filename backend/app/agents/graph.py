from langgraph.graph import StateGraph, START, END

from app.agents.state import HospitalState
from app.agents.router import classify_intent

from langgraph.checkpoint.memory import MemorySaver
# MemorySaver is LangGraph's in-memory checkpoint storage.
# It allows your graph to:
# - Save conversation state after execution.
# - Retrieve previous state for the same conversation.
# - Maintain conversation history across multiple requests.

# Request	        thread_id	Memory
# First question	user_101	Saved
# Second question	user_101	Previous context available
# Third question	user_202	Separate conversation
# Different thread IDs mean separate conversation histories


from app.agents.agents import (
    hospital_info_agent,
    appointment_agent,
    emergency_agent,
    unknown_agent
)

#memory instance
memory = MemorySaver()

# Why outside the graph?
# We create one shared checkpointer instance so multiple requests can access their respective conversation checkpoints.

# Create the graph
workflow = StateGraph(HospitalState)


# Add router node
workflow.add_node(
    "router",
    classify_intent
)

workflow.add_node(
    "hospital_info",
    hospital_info_agent
)

workflow.add_node(
    "appointment",
    appointment_agent
)

workflow.add_node(
    "emergency",
    emergency_agent
)

workflow.add_node(
    "unknown",
    unknown_agent
)

# Connect START to router
workflow.add_edge(
    START,
    "router"
)


# Define conditional routing
def route_by_intent(state: HospitalState):

    return state["intent"]


workflow.add_conditional_edges(
    "router",
    route_by_intent,
    {
        "hospital_info": "hospital_info",
        "appointment": "appointment",
        "emergency": "emergency",
        "unknown": "unknown"
    }
)

# Step 5: Connect agents to END
workflow.add_edge("hospital_info", END)

workflow.add_edge("appointment", END)

workflow.add_edge("emergency", END)

workflow.add_edge("unknown", END)

# Compile the graph
# hospital_graph = workflow.compile()

# Now LangGraph will save and restore state using the configured checkpointer.
hospital_graph = workflow.compile(
    checkpointer=memory
)
