
import os
import time
import uuid
import secrets
import threading

from concurrent.futures import ThreadPoolExecutor

import httpx

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response, StreamingResponse
from starlette.background import BackgroundTask


app = FastAPI(title="Ollama Background Proxy")

OLLAMA_URL = "http://127.0.0.1:11434"

PROXY_TOKEN = os.getenv("OLLAMA_PROXY_TOKEN")

TIMEOUT = httpx.Timeout(
    connect=15.0,
    read=None,
    write=30.0,
    pool=15.0
)

# Only one Ollama generation at a time.
executor = ThreadPoolExecutor(max_workers=1)

jobs = {}
jobs_lock = threading.Lock()

JOB_TTL = 3600
MAX_ACTIVE_JOBS = 20


# ==========================================================
# AUTHENTICATION
# ==========================================================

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


# ==========================================================
# JOB CLEANUP
# ==========================================================

def cleanup_old_jobs():

    current_time = time.time()

    with jobs_lock:

        expired_jobs = [

            job_id

            for job_id, job in jobs.items()

            if job["status"] in ("completed", "failed")

            and current_time - job["updated_at"] > JOB_TTL

        ]

        for job_id in expired_jobs:

            jobs.pop(job_id, None)


# ==========================================================
# BACKGROUND OLLAMA GENERATION
# ==========================================================

def execute_ollama_job(job_id: str, body: dict):

    try:

        with jobs_lock:

            jobs[job_id]["status"] = "running"

            jobs[job_id]["updated_at"] = time.time()

        with httpx.Client(timeout=None) as client:

            response = client.post(

                f"{OLLAMA_URL}/api/generate",

                json={
                    **body,
                    "stream": False
                }

            )

            response.raise_for_status()

            result = response.json()

        with jobs_lock:

            jobs[job_id]["status"] = "completed"

            jobs[job_id]["result"] = result

            jobs[job_id]["updated_at"] = time.time()

    except Exception as error:

        with jobs_lock:

            if job_id in jobs:

                jobs[job_id]["status"] = "failed"

                jobs[job_id]["error"] = str(error)

                jobs[job_id]["updated_at"] = time.time()


# ==========================================================
# CREATE GENERATION JOB
# ==========================================================

@app.post("/proxy/jobs/generate")
async def create_generation_job(request: Request):

    verify_token(request)

    cleanup_old_jobs()

    try:

        body = await request.json()

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail="Invalid JSON request"
        )

    if not isinstance(body, dict):

        raise HTTPException(
            status_code=400,
            detail="Request body must be a JSON object"
        )

    if not body.get("model") or not body.get("prompt"):

        raise HTTPException(
            status_code=400,
            detail="Model and prompt are required"
        )

    with jobs_lock:

        active_jobs = sum(

            1

            for job in jobs.values()

            if job["status"] in ("queued", "running")

        )

        if active_jobs >= MAX_ACTIVE_JOBS:

            raise HTTPException(
                status_code=429,
                detail="Too many active generation jobs"
            )

        job_id = str(uuid.uuid4())

        jobs[job_id] = {

            "status": "queued",

            "result": None,

            "error": None,

            "created_at": time.time(),

            "updated_at": time.time()

        }

    try:

        executor.submit(
            execute_ollama_job,
            job_id,
            body
        )

    except Exception as error:

        with jobs_lock:

            jobs[job_id]["status"] = "failed"

            jobs[job_id]["error"] = str(error)

            jobs[job_id]["updated_at"] = time.time()

        raise HTTPException(
            status_code=500,
            detail="Unable to start generation job"
        )

    return {

        "job_id": job_id,

        "status": "queued"

    }


# ==========================================================
# CHECK GENERATION JOB
# ==========================================================

@app.get("/proxy/jobs/{job_id}")
def get_generation_job(
    job_id: str,
    request: Request
):

    verify_token(request)

    with jobs_lock:

        job = jobs.get(job_id)

        if not job:

            raise HTTPException(
                status_code=404,
                detail="Generation job not found"
            )

        return {

            "job_id": job_id,

            "status": job["status"],

            "result": job["result"],

            "error": job["error"]

        }


# ==========================================================
# STREAM CLEANUP
# ==========================================================

async def cleanup(client, upstream):

    await upstream.aclose()

    await client.aclose()


# ==========================================================
# EXISTING STREAMING PROXY
# ==========================================================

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


# ==========================================================
# GENERATE
# ==========================================================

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
        "POST",
        "/api/generate",
        body
    )


# ==========================================================
# CHAT
# ==========================================================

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
        "POST",
        "/api/chat",
        body
    )


# ==========================================================
# MODEL TAGS
# ==========================================================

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


# ==========================================================
# MODEL VERSION
# ==========================================================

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
