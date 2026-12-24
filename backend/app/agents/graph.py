#This is the brain of our workflow architecture.
# StateGraph-Creates a graph-based workflow
# START-Starting point
# END-Ending point
# A graph contains nodes and edges.
# - Node = A function that performs some work.
# - Edge = A connection between two nodes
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
    general_agent,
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

# Now your graph contains five nodes:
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
    "general",
    general_agent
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
# This means the router always executes first
workflow.add_edge(
    START,
    "router"
)


# Define conditional routing
# This function reads the intent from the current state.
# Suppose - state["intent"] = "hospital_info"
# Then the function returns: - "hospital_info"
def route_by_intent(state: HospitalState):

    return state["intent"]


# This is the most important routing logic
# It tells LangGraph: - After the router finishes, check its intent and select the corresponding node.
workflow.add_conditional_edges(
    "router",
    route_by_intent,
    {
        "general": "general",
        "hospital_info": "hospital_info",
        "appointment": "appointment",
        "emergency": "emergency",
        "unknown": "unknown"
    }
)

# Step 5: Connect agents to END
workflow.add_edge("general", END)

workflow.add_edge("hospital_info", END)

workflow.add_edge("appointment", END)

workflow.add_edge("emergency", END)

workflow.add_edge("unknown", END)
# After any agent completes, the workflow ends.

# Compile the graph
# hospital_graph = workflow.compile()

# Now LangGraph will save and restore state using the configured checkpointer.
hospital_graph = workflow.compile(
    checkpointer=memory
)


# The graph is constructed and compiled when graph.py is imported, not every time a patient asks a question. Its nodes execute when invoke() is called.