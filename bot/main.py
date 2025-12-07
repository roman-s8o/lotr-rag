import asyncio
import logging
from aiogram import Bot, Dispatcher
from config.settings import settings
from bot.handlers import router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    if not settings.BOT_TOKEN:
        logger.error("BOT_TOKEN is not set in environment variables")
        return
    
    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()
    
    dp.include_router(router)
    
    logger.info("Bot started")
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())


