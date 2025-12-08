from typing import Dict, Any, List
import ollama
import re
from config.settings import settings
from rag.retriever import Retriever
from rag.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE, NO_CONTEXT_RESPONSE, PARTIAL_CONTEXT_RESPONSE

class Generator:
    def __init__(self):
        self.retriever = Retriever()
    
    def _validate_answer_against_context(self, answer: str, context: str, question: str) -> bool:
        answer_lower = answer.lower()
        context_lower = context.lower()
        
        if "exact quote" in question.lower() or "exact words" in question.lower():
            if '"' in answer or "'" in answer:
                quote_match = re.search(r'["\']([^"\']+)["\']', answer)
                if quote_match:
                    quote = quote_match.group(1).lower()
                    if quote not in context_lower:
                        return False
        
        if "three" in question.lower() or "five" in question.lower() or "list" in question.lower():
            list_items = re.findall(r'[-•]\s*([^.\n]+)', answer)
            if list_items:
                for item in list_items[:5]:
                    item_clean = item.strip().lower()
                    if len(item_clean) > 10:
                        if item_clean not in context_lower and not any(word in context_lower for word in item_clean.split()[:3]):
                            return False
        
        return True
    
    def _check_for_hallucination_indicators(self, answer: str) -> bool:
        hallucination_patterns = [
            r"according to.*sources?",
            r"it is likely",
            r"probably",
            r"may have",
            r"could be",
            r"it seems",
            r"based on.*knowledge"
        ]
        
        answer_lower = answer.lower()
        for pattern in hallucination_patterns:
            if re.search(pattern, answer_lower):
                return True
        return False
    
    def generate_answer(self, question: str) -> Dict[str, Any]:
        retrieved_results = self.retriever.search(question)
        
        if not retrieved_results:
            return {
                "answer": NO_CONTEXT_RESPONSE,
                "sources": []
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
        
        if self._check_for_hallucination_indicators(raw_answer):
            raw_answer = PARTIAL_CONTEXT_RESPONSE + " " + raw_answer
        
        if not self._validate_answer_against_context(raw_answer, context, question):
            if "exact quote" in question.lower() or "exact words" in question.lower():
                raw_answer = "The exact quote is not present in the provided excerpts."
            elif "three" in question.lower() or "five" in question.lower() or "list" in question.lower():
                raw_answer = PARTIAL_CONTEXT_RESPONSE + " The specific items requested are not all present in the provided excerpts."
        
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
