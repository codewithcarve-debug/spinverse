import chromadb
from pathlib import Path
from chromadb.utils import embedding_functions

CHROMA_PATH = Path("chroma_data")

client = chromadb.PersistentClient(
    path=CHROMA_PATH
)

embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

idea_collection = client.get_or_create_collection(
    name="spinverse_ideas",
    embedding_function=embedding_function,
    metadata={"hnsw:space": "cosine"}
)