from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import asyncio
import os

from app.config import get_settings
from app.bot.handlers import dp, start_bot, stop_bot

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    settings = get_settings()
    
    # Запускаем бота только если токен настроен
    bot_task = None
    if settings.telegram_bot_token and settings.telegram_bot_token not in ["", "your_bot_token_here"]:
        bot_task = asyncio.create_task(start_bot())
        logger.info("Telegram bot started")
    else:
        logger.warning("Telegram bot token not configured - bot will not run")
    
    yield
    
    # Остановка
    if bot_task:
        bot_task.cancel()
        try:
            await bot_task
        except asyncio.CancelledError:
            pass
        await stop_bot()
        logger.info("Telegram bot stopped")


app = FastAPI(
    title="BookBot Gateway",
    description="API Gateway и Telegram Bot для системы бронирования книг BookBot",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {
        "service": "BookBot Gateway",
        "version": "1.0.0",
        "status": "running",
        "telegram_bot_active": bool(
            get_settings().telegram_bot_token and 
            get_settings().telegram_bot_token != "your_bot_token_here"
        )
    }


@app.get("/health")
async def health_check():
    """Проверка работоспособности"""
    return {
        "status": "healthy",
        "service": "gateway"
    }


# Точка входа для uvicorn
if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(app, host="0.0.0.0", port=settings.port)
