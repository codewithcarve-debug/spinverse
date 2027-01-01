
import os
import secrets

import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response, StreamingResponse
from starlette.background import BackgroundTask

app = FastAPI()

OLLAMA_URL = "http://127.0.0.1:11434"

PROXY_TOKEN = os.getenv("OLLAMA_PROXY_TOKEN")

TIMEOUT = httpx.Timeout(
    connect=15.0,
    read=None,
    write=30.0,
    pool=15.0
)


# ==========================================
# AUTHENTICATION
# ==========================================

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
# STREAM CLEANUP
# ==========================================

async def cleanup(client, upstream):

    await upstream.aclose()
    await client.aclose()


# ==========================================
# STREAMING PROXY
# ==========================================

async def forward_stream(
    method: str,
    endpoint: str,
    body=None
):

    client = httpx.AsyncClient(timeout=TIMEOUT)

    try:

        request = client.build_request(
            method=method,
            url=f"{OLLAMA_URL}{endpoint}",
            json=body if body is not None else None
        )

        upstream = await client.send(
            request,
            stream=True
        )

    except httpx.TimeoutException:

        await client.aclose()

        raise HTTPException(
            status_code=504,
            detail="Ollama request timed out"
        )

    except httpx.HTTPError:

        await client.aclose()

        raise HTTPException(
            status_code=502,
            detail="Unable to connect to Ollama"
        )

    headers = {
        "Cache-Control": "no-cache",
        "X-Accel-Buffering": "no"
    }

    content_type = upstream.headers.get("content-type")

    if content_type:
        headers["Content-Type"] = content_type

    return StreamingResponse(
        content=upstream.aiter_raw(),
        status_code=upstream.status_code,
        headers=headers,
        background=BackgroundTask(
            cleanup,
            client,
            upstream
        )
    )


# ==========================================
# GENERATE
# ==========================================

@app.post("/api/generate")
async def generate(request: Request):

    verify_token(request)

    try:
        body = await request.json()
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON request"
        )

    return await forward_stream(
        method="POST",
        endpoint="/api/generate",
        body=body
    )


# ==========================================
# CHAT
# ==========================================

@app.post("/api/chat")
async def chat(request: Request):

    verify_token(request)

    try:
        body = await request.json()
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON request"
        )

    return await forward_stream(
        method="POST",
        endpoint="/api/chat",
        body=body
    )


# ==========================================
# MODEL TAGS
# ==========================================

@app.get("/api/tags")
async def tags(request: Request):

    verify_token(request)

    try:

        async with httpx.AsyncClient(timeout=30) as client:

            response = await client.get(
                f"{OLLAMA_URL}/api/tags"
            )

            return Response(
                content=response.content,
                status_code=response.status_code,
                media_type=response.headers.get(
                    "content-type",
                    "application/json"
                )
            )

    except httpx.HTTPError:

        raise HTTPException(
            status_code=502,
            detail="Unable to fetch Ollama models"
        )


# ==========================================
# MODEL VERSION
# ==========================================

@app.get("/api/version")
async def version(request: Request):

    verify_token(request)

    try:

        async with httpx.AsyncClient(timeout=30) as client:

            response = await client.get(
                f"{OLLAMA_URL}/api/version"
            )

            return Response(
                content=response.content,
                status_code=response.status_code,
                media_type=response.headers.get(
                    "content-type",
                    "application/json"
                )
            )

    except httpx.HTTPError:

        raise HTTPException(
            status_code=502,
            detail="Unable to fetch Ollama version"
        )
