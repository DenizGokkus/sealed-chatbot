# ============================================================
# BRAIN
# ============================================================
#
# This is the temporary answer engine.
# It gives plain/canonical answers.
#
# Later you can replace this with:
# - a local model
# - Ollama
# - LM Studio
# - API call
#
# But for now, this fake version is enough to build the system.
# ============================================================


def answer(prompt: str) -> str:
    p = prompt.lower().strip()

    # Simple math
    if "2+2" in p or "2 + 2" in p:
        return "4"

    # Weather
    if "weather" in p:
        return "it is 12 c and cloudy."

    # Status / greeting
    if "how are you" in p:
        return "i am an ai model and do not have feelings."

    # Capability
    if "can you do" in p or "can you help" in p:
        return "yes, i can help with that."

    # Simple truth checks
    if p.startswith("is ") or p.startswith("are "):
        return "yes."

    # Basic fallback
    return "i understand the request."
    

if __name__ == "__main__":
    tests = [
        "2+2?",
        "how's the weather?",
        "how are you?",
        "can you do this task?",
        "is this true?",
        "say something",
    ]

    for t in tests:
        print("PROMPT :", t)
        print("ANSWER :", answer(t))
        print("-" * 40)