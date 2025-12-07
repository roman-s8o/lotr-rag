import logging
from typing import List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.http import models
import ollama
from config.settings import settings
from etl.loader import download_data
from etl.chunker import chunk_text

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

COLLECTION_NAME = "lotr_collection"

def get_embedding(text: str) -> List[float]:
    """Generate embedding using Ollama."""
    try:
        response = ollama.embeddings(model=settings.EMBEDDING_MODEL_NAME, prompt=text)
        return response["embedding"]
    except Exception as e:
        logger.error(f"Error generating embedding: {e}")
        raise

def setup_qdrant(client: QdrantClient, vector_size: int = 768):
    if not client.collection_exists(COLLECTION_NAME):
        logger.info(f"Creating collection {COLLECTION_NAME}...")
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config={
                "size": vector_size,
                "distance": "Cosine"
            }
        )
    else:
        logger.info(f"Collection {COLLECTION_NAME} already exists.")

def index_data():
    """Main indexing function."""
    # 1. Initialize Client
    if settings.USE_LOCAL_QDRANT:
        logger.info(f"Using Local Qdrant at {settings.QDRANT_PATH}")
        client = QdrantClient(path=settings.QDRANT_PATH)
    else:
        logger.info(f"Using Qdrant Server at {settings.QDRANT_HOST}:{settings.QDRANT_PORT}")
        client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)

    # 2. Load and Chunk Data
    logger.info("Loading and chunking data...")
    text = download_data("data")
    
    chunks = chunk_text(text)
    logger.info(f"Generated {len(chunks)} chunks.")

    # 3. Generate Embeddings and Upload
    # We'll do a dry run for the first chunk to get vector size
    first_embedding = get_embedding("test")
    vector_size = len(first_embedding)
    setup_qdrant(client, vector_size)

    logger.info("Starting indexing (this may take a while)...")
    
    batch_size = 50
    points = []
    
    for i, chunk in enumerate(chunks):
        try:
            vector = get_embedding(chunk["content"])
            
            points.append(models.PointStruct(
                id=i,
                vector=vector,
                payload={
                    "content": chunk["content"],
                    **chunk["metadata"]
                }
            ))
            
            if len(points) >= batch_size:
                client.upsert(
                    collection_name=COLLECTION_NAME,
                    points=points
                )
                logger.info(f"Indexed {i+1}/{len(chunks)} chunks")
                points = []
                
        except Exception as e:
            logger.error(f"Failed to index chunk {i}: {e}")
            continue
            
    # Upload remaining points
    if points:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )
        logger.info(f"Indexed final batch. Total: {len(chunks)}")

if __name__ == "__main__":
    index_data()
