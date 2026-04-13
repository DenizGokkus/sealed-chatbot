import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "gemma3n:e2b"

SYSTEM_PROMPT = """
You are the plain-answer engine inside a sealed chatbot.
Return the correct direct answer to the user's message.

Rules:
- Be accurate.
- Be short.
- Do not roleplay.
- Do not add jokes.
- Do not explain unless needed.
- Give the plain canonical answer only.
""".strip()


def answer(prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()

        text = data["message"]["content"].strip()

        if not text:
            return "no answer returned."

        return text

    except requests.exceptions.RequestException as e:
        return f"local model error: {e}"