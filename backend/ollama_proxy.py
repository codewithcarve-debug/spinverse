
import os
import secrets

import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response

app = FastAPI()

OLLAMA_URL = "http://127.0.0.1:11434"
PROXY_TOKEN = os.getenv("OLLAMA_PROXY_TOKEN")


def verify_token(request: Request):

    auth = request.headers.get("Authorization", "")

    if not PROXY_TOKEN or not secrets.compare_digest(
        auth,
        f"Bearer {PROXY_TOKEN}"
    ):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )


# ==========================================
# GENERATE
# ==========================================

@app.post("/api/generate")
async def generate(request: Request):

    verify_token(request)

    body = await request.json()

    async with httpx.AsyncClient(timeout=300) as client:

        response = await client.post(
            f"{OLLAMA_URL}/api/generate",
            json=body
        )

    return Response(
        content=response.content,
        status_code=response.status_code,
        media_type="application/json"
    )


# ==========================================
# CHAT
# ==========================================

@app.post("/api/chat")
async def chat(request: Request):

    verify_token(request)

    body = await request.json()

    async with httpx.AsyncClient(timeout=300) as client:

        response = await client.post(
            f"{OLLAMA_URL}/api/chat",
            json=body
        )

    return Response(
        content=response.content,
        status_code=response.status_code,
        media_type="application/json"
    )


# ==========================================
# MODEL TAGS
# ==========================================

@app.get("/api/tags")
async def tags(request: Request):

    verify_token(request)

    async with httpx.AsyncClient(timeout=30) as client:

        response = await client.get(
            f"{OLLAMA_URL}/api/tags"
        )

    return Response(
        content=response.content,
        status_code=response.status_code,
        media_type="application/json"
    )
