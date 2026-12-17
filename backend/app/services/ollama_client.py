import json
from urllib.request import Request, urlopen


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"


class OllamaError(Exception):
    """Raised when the local Ollama model cannot generate a response."""


def generate_answer(prompt: str) -> str:
    """Generate an answer using the local Ollama LLM."""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
    }

    request = Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

        answer = result.get("response", "").strip()

        if not answer:
            raise OllamaError("Ollama returned an empty response.")

        return answer

    except Exception as error:
        raise OllamaError(
            "Could not generate a response from the local Ollama model."
        ) from error