from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import Settings

from app.core.config import settings
from app.api.router import api_router
from app.api.agentRouter import agent_api_router

app = FastAPI(title=settings.APP_NAME, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=Settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")
app.include_router(agent_api_router, prefix="/agent/api")


@app.get("/")
def root():
    return {"message": "Welcome to Spinverse API", "status": "running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    print("Idea Generation Enabled:", settings.ALLOW_IDEA_GENERATION)
    print("Ollama Proxy Enabled:", settings.ALLOW_OLLAMA_USE_PROXY)
    print("AI Conversation Enabled:", settings.ALLOW_AI_CONVERSATION)
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)