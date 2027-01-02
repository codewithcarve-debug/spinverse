
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    APP_NAME = os.getenv("APP_NAME", "Spinverse API")
    DATABASE_URL = os.getenv("DATABASE_URL")
    SECRET_KEY = os.getenv("SECRET_KEY")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    MODEL = os.getenv("MODEL")
    IDEA_SIMILARITY_THRESHOLD = int(os.getenv("IDEA_SIMILARITY_THRESHOLD", "40"))
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
    OLLAMA_PROXY_TOKEN = os.getenv("OLLAMA_PROXY_TOKEN")

    ALLOW_OLLAMA_USE_PROXY = (
        os.getenv("ALLOW_OLLAMA_USE_PROXY", "False").strip().lower() == "false"
    )
    ALLOW_IDEA_GENERATION = (
        os.getenv("ALLOW_IDEA_GENERATION", "True").strip().lower() == "true"
    )
    ALLOW_AI_CONVERSATION = (
            os.getenv("ALLOW_AI_CONVERSATION", "True").strip().lower() == "true"
        )

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://localhost:5174,http://localhost:5175,http://127.0.0.1:5173,http://127.0.0.1:5174"
        ).split(",")
    ]


settings = Settings()


if not settings.DATABASE_URL:
    raise ValueError("DATABASE_URL is missing. Configure it in .env")

if not settings.SECRET_KEY or settings.SECRET_KEY == "replace_with_a_long_random_secret":
    raise ValueError("Set a strong SECRET_KEY in .env before starting the API")
