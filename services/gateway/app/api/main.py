from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import asyncio

from app.config import get_settings
from app.bot.handlers import dp, start_bot, stop_bot

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    # Запуск при старте
    settings = get_settings()
    
    if settings.telegram_bot_token and settings.telegram_bot_token != "your_bot_token_here":
        # Запускаем бота в фоне
        bot_task = asyncio.create_task(start_bot())
        logger.info("Telegram bot started")
    else:
        logger.warning("Telegram bot token not configured")
        bot_task = None
    
    yield
    
    # Остановка при завершении
    if bot_task:
        bot_task.cancel()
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
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Проверка работоспособности"""
    return {
        "status": "healthy",
        "service": "gateway"
    }


@app.get("/api/v1/docs")
async def get_docs():
    """Ссылка на документацию"""
    return {
        "swagger": "/docs",
        "redoc": "/redoc"
    }
