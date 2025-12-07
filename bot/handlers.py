import logging
import time
import re
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from rag.generator import Generator
from bot.formatting import format_response, format_error

router = Router()
generator = Generator()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def contains_non_latin(text: str) -> bool:
    cyrillic = re.search(r'[а-яА-ЯёЁ]', text)
    chinese = re.search(r'[\u4e00-\u9fff]', text)
    arabic = re.search(r'[\u0600-\u06ff]', text)
    return bool(cyrillic or chinese or arabic)

START_MESSAGE = """Hello! I'm a bot that answers questions about The Lord of the Rings based on the original text.

Ask me anything about the characters, plot, or events from the books, and I'll provide answers based strictly on the source material.

Use /help to see example questions."""

HELP_MESSAGE = """Here are some example questions you can ask:

- Who is Frodo Baggins?
- What is the One Ring?
- Tell me about Gandalf
- What happens in the Shire?
- Describe the Council of Elrond
- Who is Aragorn?

Feel free to ask any question about The Lord of the Rings!"""

@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(START_MESSAGE, parse_mode="Markdown")

@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(HELP_MESSAGE, parse_mode="Markdown")

@router.message()
async def handle_question(message: Message):
    question = message.text
    
    if not question or not question.strip():
        await message.answer(format_error("empty_message"), parse_mode="Markdown")
        return
    
    greetings = ['hi', 'hello', 'hey', 'greetings', 'good morning', 'good afternoon', 'good evening']
    if question.lower().strip() in greetings or len(question.strip()) < 3:
        await message.answer("Hello! Ask me a question about The Lord of the Rings, and I'll answer based on the books. For example: 'Who is Gandalf?' or 'What is the One Ring?'")
        return
    
    if contains_non_latin(question):
        await message.answer("⚠️ Please ask your question in English.\n\n"
                           "Example: 'Who is Frodo Baggins?' or 'What is the One Ring?'")
        return
    
    start_time = time.time()
    
    try:
        response_data = generator.generate_answer(question)
        formatted_response = format_response(response_data["answer"], response_data["sources"])
        
        await message.answer(formatted_response, parse_mode="Markdown")
        
        elapsed_time = time.time() - start_time
        logger.info(f"Query processed in {elapsed_time:.2f}s")
        
    except ConnectionError:
        await message.answer(format_error("qdrant_unavailable"), parse_mode="Markdown")
        logger.error("Qdrant connection error")
        
    except Exception as e:
        error_message = str(e).lower()
        
        if "ollama" in error_message or "connection" in error_message:
            await message.answer(format_error("ollama_unavailable"), parse_mode="Markdown")
            logger.error(f"Ollama error: {e}")
        else:
            await message.answer(format_error("general_error"), parse_mode="Markdown")
            logger.error(f"Unexpected error: {e}")


