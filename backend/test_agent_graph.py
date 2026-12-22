from app.agents.graph import hospital_graph


questions = [
    "Where is the Cardiology department?",
    "I want to book an appointment",
    "I have severe chest pain"
]


for question in questions:

    result = hospital_graph.invoke({
        "question": question,
        "intent": "",
        "response": ""
    })

    print("\nQuestion:", question)
    print("Detected Intent:", result["intent"])
    print("Response:", result["response"])