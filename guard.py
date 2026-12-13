"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re  # A1

# A2 — matches E012, e017, etc. Word boundaries prevent partial matches inside longer words.
_STAFF_ID = re.compile(r"\b[Ee]\d{3}\b")


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # A3 — find every staff ID mentioned in the message
    matches = _STAFF_ID.findall(text)

    # A4 — normalise to upper case and compare to the asker's own ID
    for match in matches:
        if match.upper() != asker_id.upper():
            return {
                "title": "Access refused",
                "reason": "You can only ask about your own expense claims.",
            }

    # A5 — no foreign ID found
    return None
