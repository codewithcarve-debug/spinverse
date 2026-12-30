import chromadb
from pathlib import Path
from chromadb.utils import embedding_functions
from app.core.config import Settings

CHROMA_PATH = Path("chroma_data")

client = chromadb.PersistentClient(
    path=CHROMA_PATH
)

embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name=Settings.EMBEDDING_MODEL
)

idea_collection = client.get_or_create_collection(
    name="spinverse_ideas",
    embedding_function=embedding_function,
    metadata={"hnsw:space": "cosine"}
)