from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Настройки приложения"""
    
    # Telegram
    telegram_bot_token: str = ""
    
    # Redis
    redis_url: str = "redis://redis:6379/0"
    
    # Сервисы
    users_service_url: str = "http://users:8001"
    books_service_url: str = "http://books:8002"
    ai_search_service_url: str = "http://ai-search:8003"
    
    # Порт
    port: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Получить кэшированные настройки"""
    return Settings()
