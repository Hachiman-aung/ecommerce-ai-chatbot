import httpx
from app.config import settings


def generate_embedding(text: str) -> list[float]:
    """Generates embeddings locally using bge-m3-Q2_K.gguf via Ollama."""
    if not text:
        return []

    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                f"{settings.OLLAMA_BASE_URL}/api/embeddings",
                json={
                    "model": "bge-m3",
                    "prompt": text
                }
            )
            response.raise_for_status()
            return response.json().get("embedding", [])
    except Exception as e:
        print(f"Error generating embedding via Ollama: {e}")
        return []
