from typing import List, Dict, Any
from qdrant_client import QdrantClient
import ollama
import re
from config.settings import settings

COLLECTION_NAME = "lotr_collection"

class Retriever:
    def __init__(self):
        if settings.USE_LOCAL_QDRANT:
            self.client = QdrantClient(path=settings.QDRANT_PATH)
        else:
            self.client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
    
    def get_embedding(self, text: str) -> List[float]:
        response = ollama.embeddings(model=settings.EMBEDDING_MODEL_NAME, prompt=text)
        return response["embedding"]
    
    def search(self, query: str) -> List[Dict[str, Any]]:
        query_vector = self.get_embedding(query)
        
        search_response = self.client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=settings.TOP_K,
            score_threshold=settings.SIMILARITY_THRESHOLD
        )
        
        results = []
        for scored_point in search_response.points:
            results.append({
                "content": scored_point.payload.get("content", ""),
                "volume": scored_point.payload.get("volume", "Unknown"),
                "book": scored_point.payload.get("book", "Unknown"),
                "chapter": scored_point.payload.get("chapter", "Unknown"),
                "score": scored_point.score
            })
        
        return results
    
    def format_context(self, results: List[Dict[str, Any]]) -> str:
        if not results:
            return ""
        
        context_parts = []
        for i, result in enumerate(results, 1):
            volume = result.get("volume", "Unknown")
            book = result.get("book", "Unknown")
            chapter = result.get("chapter", "Unknown")
            chapter = re.sub(r'####-', '', chapter)
            
            content = result.get("content", "")
            content = re.sub(r'####-', '', content).strip()
            
            context_parts.append(
                f"[Excerpt {i} - {volume}, {book}, {chapter}]\n{content}"
            )
        
        return "\n\n".join(context_parts)


