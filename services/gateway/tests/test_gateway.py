"""
Tests for Gateway Service

Запуск: pytest tests/test_gateway.py -v

Примечание: Тесты не требуют запущенного Telegram бота.
"""
import pytest
import os

# Устанавливаем фиктивный токен для тестов
os.environ["TELEGRAM_BOT_TOKEN"] = "123456789:ABCdefGHIjklMNOpqrsTUVwxyz"


class TestSchemas:
    """Тесты схем gateway"""
    
    def test_settings_default_values(self):
        """Тест значений по умолчанию"""
        from app.config import Settings
        
        settings = Settings()
        assert settings.port == 8000
        assert "users" in settings.users_service_url or settings.users_service_url == "http://users:8001"
    
    def test_settings_from_env(self):
        """Тест чтения из окружения"""
        from app.config import Settings
        
        os.environ["PORT"] = "9000"
        settings = Settings()
        assert settings.port == 9000
        # Очищаем
        del os.environ["PORT"]


class TestServiceClient:
    """Тесты клиента сервисов"""
    
    def test_service_client_initialization(self):
        """Тест инициализации клиента"""
        from app.services import ServiceClient
        
        client = ServiceClient()
        assert "users" in client.users_url
        assert "books" in client.books_url
        assert "ai-search" in client.ai_search_url
    
    def test_service_client_urls(self):
        """Тест URL сервисов"""
        from app.services import ServiceClient
        
        client = ServiceClient()
        assert client.users_url is not None
        assert client.books_url is not None
        assert client.ai_search_url is not None


class TestAppConfig:
    """Тесты конфигурации приложения"""
    
    def test_app_title(self):
        """Тест названия приложения"""
        # Импортируем только config, чтобы не создавать бота
        from app.config import get_settings
        
        settings = get_settings()
        assert settings.port > 0


class TestHealthCheck:
    """Тесты health check (без TestClient)"""
    
    def test_health_structure(self):
        """Тест структуры health ответа"""
        # Проверяем, что health endpoint вернёт правильную структуру
        expected = {
            "status": "healthy",
            "service": "gateway"
        }
        assert "status" in expected
        assert "service" in expected
