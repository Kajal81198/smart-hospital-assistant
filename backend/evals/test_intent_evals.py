
import pytest

from app.agents.router import classify_intent

TEST_CASES = [
    ("Which departments are available?", "hospital_info"),
    ("What services does the hospital provide?", "hospital_info"),
    ("I want to book an appointment.", "appointment"),
    ("Please cancel my appointment.", "appointment"),
    ("I have severe chest pain.", "emergency"),
    ("I am struggling to breathe.", "emergency"),
    ("Tell me a funny joke.", "unknown"),
    ("What is the capital of India?", "unknown"),
]

@pytest.mark.parametrize("question, expected_intent", TEST_CASES)
def test_intent_classification(question, expected_intent):
    result = classify_intent(question)

    assert result == expected_intent, (
        f"Question: {question}\n"
        f"Expected: {expected_intent}\n"
        f"Got: {result}"
    )
