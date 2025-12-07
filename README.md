# LOTR RAG Telegram Bot

A Retrieval-Augmented Generation (RAG) system that answers questions about "The Lord of the Rings" trilogy using a Telegram bot interface. The system uses semantic search over the book corpus and generates answers using a local LLM.

## Architecture

The project follows a modular architecture with clear separation of concerns:

### Components

**ETL Pipeline** (`etl/`)
- `loader.py` - Extracts text from PDF source files
- `chunker.py` - Splits text into chunks with metadata (Volume, Book, Chapter)
- `indexer.py` - Generates embeddings and stores them in Qdrant vector database

**RAG Pipeline** (`rag/`)
- `retriever.py` - Performs semantic search in Qdrant using query embeddings
- `generator.py` - Orchestrates retrieval and LLM generation
- `prompts.py` - Contains system prompts and templates for LLM interaction

**Telegram Bot** (`bot/`)
- `main.py` - Bot initialization and polling setup
- `handlers.py` - Command and message handlers
- `formatting.py` - Response formatting with Markdown

**Configuration** (`config/`)
- `settings.py` - Environment variable management and configuration

### Technology Stack

- **Vector Database**: Qdrant (local embedded mode)
- **LLM**: Ollama with `gemma3:latest` for text generation
- **Embeddings**: Ollama with `nomic-embed-text:latest` (768 dimensions)
- **Bot Framework**: aiogram 3.0
- **Text Processing**: PyPDF2, langchain-text-splitters

### Data Flow

1. User sends question via Telegram
2. Bot handler validates input (language, length, greetings)
3. Query is embedded using Ollama
4. Semantic search in Qdrant retrieves top-K relevant chunks
5. Context is formatted and sent to LLM with strict prompts
6. LLM generates answer based only on retrieved context
7. Response is formatted (removes prefixes, adds source citations)
8. Formatted answer sent to user via Telegram

### Key Features

- Strict context-only answers (prevents hallucinations)
- Source citations with Volume, Book, Chapter metadata
- Markdown formatting for better readability
- Language detection (English only)
- Error handling for service unavailability
- Request processing time logging

---

# Telegram Bot Setup Instructions

Follow these steps to create your own Telegram bot and connect it to this application.

## Prerequisites

- Python 3.10 or higher
- Ollama installed and running ([https://ollama.ai](https://ollama.ai))
- Internet connection for initial setup

**Note:** The project includes a pre-indexed vector database (`qdrant_data/`) containing embeddings - the bot works out of the box. The source PDF is not included in the repository due to copyright.

## Step 1: Create a New Bot with BotFather

1. Open Telegram and search for `@BotFather`
2. Start a chat with BotFather by clicking "Start" or sending `/start`
3. Send the command `/newbot`
4. BotFather will ask you to choose a name for your bot. Enter a name (e.g., "LOTR Assistant")
5. BotFather will then ask for a username. It must end in "bot" (e.g., "lotr_assistant_bot")
6. After successful creation, BotFather will send you a message containing your bot token
7. Copy this token - it looks like: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`

## Step 2: Install Dependencies

Install all required Python packages:

```bash
pip install -r requirements.txt
```

This will install all dependencies including aiogram, qdrant-client, ollama, PyPDF2, and others.

## Step 3: Configure the Environment

1. In the project root directory, create a file named `.env`
2. Copy the contents from `env_example.txt` into your `.env` file
3. Replace `your_telegram_bot_token_here` with the token you received from BotFather

Example `.env` file:
```
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
QDRANT_HOST=localhost
QDRANT_PORT=6333
...
```

## Step 4: Install Required Models

Make sure Ollama is running with the required models:
```bash
ollama pull gemma3:latest
ollama pull nomic-embed-text:latest
```

**Note:** The pre-indexed vector database (`qdrant_data/`) is included in the repository - the bot is ready to use immediately after setup.

If you want to re-index the data from scratch (optional):
1. Place your own PDF copy of "The Lord of the Rings" trilogy in `data/lotr_trilogy.pdf`
2. Run the indexer:
   ```bash
   python -m etl.indexer
   ```
   This takes approximately 10-15 minutes and will regenerate the vector database.

## Step 5: Start the Bot

1. Start the bot:
   ```bash
   python -m bot.main
   ```

2. You should see "Bot started" in the console
3. Open Telegram and search for your bot by username
4. Click "Start" and try asking a question about The Lord of the Rings

## Troubleshooting

- If the bot doesn't respond, check that the BOT_TOKEN in `.env` is correct
- Make sure Ollama is running: `ollama list` should show your models
- Verify that `qdrant_data/` folder exists in the project directory
- Look at the console logs for any error messages
- Check that Ollama service is accessible: `curl http://localhost:11434`

## Security Note

Never share your bot token publicly or commit it to version control. The `.env` file should remain private.

## Legal Note

The vector database (`qdrant_data/`) contains embeddings (mathematical representations) derived from "The Lord of the Rings" and is included for demonstration purposes. The source PDF is not included. For production use, ensure you have appropriate rights to use the source material.

