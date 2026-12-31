import os
from ollama import Client

OLLAMA_HOST = os.getenv(
    "OLLAMA_HOST",
    "http://127.0.0.1:11434"
)

OLLAMA_PROXY_TOKEN = os.getenv("OLLAMA_PROXY_TOKEN")

ollama_client = Client(
    host=OLLAMA_HOST,
    headers={
        "Authorization": f"Bearer {OLLAMA_PROXY_TOKEN}"
    } if OLLAMA_PROXY_TOKEN else {},
    timeout=300
)