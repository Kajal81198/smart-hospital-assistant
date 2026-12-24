
import re
#python reguler expression library

# Potential emergency symptom patterns
EMERGENCY_PATTERNS = [
    r"\bchest pain\b",
    r"\bchest pressure\b",
    r"\bdifficulty breathing\b",
    r"\bshortness of breath\b",
    r"\bstruggling to breathe\b",
    r"\bunable to breathe\b",
    r"\bnot able to breathe\b",
    r"\b(?:cannot|can\s+not|can't|cant)\s+(?:breathe|breath)\b",
    r"\bgasping for air\b",
    r"\bsevere bleeding\b",
    r"\bunconscious\b",
    r"\bsuddenly collapsed\b",
    r"\bseizure\b",
]


def check_emergency(question: str) -> bool:
    """
    Checks whether a question contains
    known potential emergency indicators.

    Returns:
        True: Potential emergency detected.
        False: No configured pattern detected.
    """

    normalized_question = question.lower().replace("’", "'")

    for pattern in EMERGENCY_PATTERNS:

        if re.search(pattern, normalized_question):
            print("POTENTIAL EMERGENCY DETECTED")
            return True

    return False
