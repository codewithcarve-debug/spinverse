import os
from ollama import Client
from app.core.config import Settings

ollama_client = Client(
    host=Settings.OLLAMA_HOST,
    headers={
        "Authorization": f"Bearer {Settings.OLLAMA_PROXY_TOKEN}"
    } if Settings.OLLAMA_PROXY_TOKEN else {},
    timeout=300
)