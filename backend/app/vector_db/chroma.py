import chromadb
from pathlib import Path
from chromadb.utils import embedding_functions
from app.core.config import Settings

CHROMA_PATH = Path("chroma_data")

client = None
embedding_function = None
idea_collection = None


def get_idea_collection():

    global client, embedding_function, idea_collection

    if idea_collection is None:

        client = chromadb.PersistentClient(
            path=str(CHROMA_PATH)
        )

        embedding_function = (
            embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name=Settings.EMBEDDING_MODEL
            )
        )

        idea_collection = client.get_or_create_collection(
            name="spinverse_ideas",
            embedding_function=embedding_function,
            metadata={"hnsw:space": "cosine"}
        )

    return idea_collection