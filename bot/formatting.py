import re
from typing import List, Dict, Any

def format_response(answer: str, sources: List[Dict[str, Any]]) -> str:
    answer = re.sub(r'^Based on the provided (text )?excerpts?,?\s*', '', answer, flags=re.IGNORECASE)
    answer = re.sub(r'^According to the (provided )?(text )?excerpts?,?\s*', '', answer, flags=re.IGNORECASE)
    
    answer = re.sub(
        r"I don't have sufficient information in the provided text to answer this question accurately\.",
        "This information is not present in The Lord of the Rings corpus provided to the assistant.",
        answer,
        flags=re.IGNORECASE
    )
    
    answer = re.sub(
        r"I don't have sufficient information.*?accurately\.",
        "This information is not present in The Lord of the Rings corpus provided to the assistant.",
        answer,
        flags=re.IGNORECASE
    )
    
    response_parts = [answer]
    
    no_info_patterns = [
        "don't have sufficient information",
        "no information",
        "not present in",
        "not available in"
    ]
    
    if any(pattern in answer.lower() for pattern in no_info_patterns):
        return answer
    
    if sources:
        source_lines = []
        for source in sources:
            volume = source.get("volume", "Unknown Volume")
            book = source.get("book", "Unknown Book")
            chapter = source.get("chapter", "Unknown Chapter")
            source_lines.append(f"  • _{volume}, {book}, {chapter}_")
        
        if len(source_lines) == 1:
            response_parts.append(f"\n*Source:*")
        else:
            response_parts.append(f"\n*Sources:*")
        response_parts.extend(source_lines)
    
    return "\n".join(response_parts)

def format_error(error_type: str) -> str:
    error_messages = {
        "empty_message": "⚠️ You sent an empty message. Please ask a question about The Lord of the Rings.",
        "qdrant_unavailable": "⚠️ *Error:* Vector database is currently unavailable. Please try again later.",
        "ollama_unavailable": "⚠️ *Error:* LLM orchestrator (Ollama) is currently unavailable. Please try again later.",
        "general_error": "⚠️ *Error:* An unexpected error occurred. Please try again."
    }
    
    return error_messages.get(error_type, error_messages["general_error"])
