from typing import Dict, Any, List
import ollama
from config.settings import settings
from rag.retriever import Retriever
from rag.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE, NO_CONTEXT_RESPONSE

class Generator:
    def __init__(self):
        self.retriever = Retriever()
    
    def generate_answer(self, question: str) -> Dict[str, Any]:
        retrieved_results = self.retriever.search(question)
        
        if not retrieved_results:
            return {
                "answer": NO_CONTEXT_RESPONSE,
                "sources": [],
                "quote": None
            }
        
        context = self.retriever.format_context(retrieved_results)
        
        user_prompt = USER_PROMPT_TEMPLATE.format(
            context=context,
            question=question
        )
        
        response = ollama.chat(
            model=settings.MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            options={
                "temperature": settings.LLM_TEMPERATURE,
                "num_predict": 2048
            }
        )
        
        raw_answer = response["message"]["content"].strip()
        
        if settings.MAX_RESPONSE_LENGTH and len(raw_answer) > settings.MAX_RESPONSE_LENGTH:
            raw_answer = raw_answer[:settings.MAX_RESPONSE_LENGTH - 3] + "..."
        
        formatted_response = self._format_response(raw_answer, retrieved_results)
        
        return formatted_response
    
    def _format_response(self, answer: str, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        sources = []
        
        if results:
            best_result = results[0]
            volume = best_result.get("volume", "Unknown")
            book = best_result.get("book", "Unknown")
            chapter = best_result.get("chapter", "Unknown")
            sources.append({
                "volume": volume,
                "book": book,
                "chapter": chapter
            })
        
        return {
            "answer": answer,
            "sources": sources
        }
    
    def format_final_response(self, response_data: Dict[str, Any]) -> str:
        answer = response_data["answer"]
        sources = response_data["sources"]
        quote = response_data["quote"]
        
        if not sources:
            return answer
        
        parts = [answer]
        
        if quote:
            parts.append(f'\nQuote: "{quote}"')
        
        if sources:
            parts.append("\nSources:")
            for source in sources:
                parts.append(f"- {source['book']}, {source['chapter']}")
        
        return "\n".join(parts)


