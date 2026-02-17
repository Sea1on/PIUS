"""
Tests for AI Search Service

Запуск: pytest tests/test_ai_search.py -v

Примечание: Тесты используют моки для OpenRouter API.
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Тестовый клиент"""
    with TestClient(app) as c:
        yield c


class TestHealthCheck:
    """Тесты health check"""
    
    def test_health_check(self, client):
        """Тест проверки работоспособности"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "ai-search"


class TestModelsEndpoint:
    """Тесты эндпоинта моделей"""
    
    def test_models_endpoint(self, client):
        """Тест получения информации о модели"""
        response = client.get("/models")
        assert response.status_code == 200
        data = response.json()
        assert "current_model" in data
        assert data["provider"] == "OpenRouter"


class TestRecommendValidation:
    """Тесты валидации рекомендаций"""
    
    def test_recommend_request_validation_empty(self, client):
        """Тест валидации пустого запроса"""
        response = client.post("/recommend", json={})
        assert response.status_code == 422
    
    def test_recommend_request_validation_no_preferences(self, client):
        """Тест без обязательного поля preferences"""
        response = client.post("/recommend", json={"limit": 5})
        assert response.status_code == 422
    
    def test_recommend_request_validation_invalid_limit(self, client):
        """Тест с невалидным limit"""
        response = client.post("/recommend", json={
            "preferences": "test",
            "limit": 100  # Максимум 20
        })
        assert response.status_code == 422


class TestAnalyzeValidation:
    """Тесты валидации анализа"""
    
    def test_analyze_request_validation_empty(self, client):
        """Тест пустого запроса"""
        response = client.post("/analyze", json={})
        assert response.status_code == 422


class TestSearchValidation:
    """Тесты валидации поиска"""
    
    def test_search_request_validation_empty(self, client):
        """Тест пустого запроса"""
        response = client.post("/search", json={})
        assert response.status_code == 422


class TestSchemas:
    """Тесты схем"""
    
    def test_recommendation_request_schema(self):
        """Тест схемы запроса рекомендаций"""
        from app.schemas import RecommendationRequest
        
        schema = RecommendationRequest(
            preferences="I like sci-fi",
            limit=3
        )
        assert schema.preferences == "I like sci-fi"
        assert schema.limit == 3
    
    def test_analyze_request_schema(self):
        """Тест схемы анализа"""
        from app.schemas import AnalyzePreferencesRequest
        
        schema = AnalyzePreferencesRequest(
            reading_history=[
                {"title": "Book 1", "author": "Author 1", "genre": "Fiction"}
            ]
        )
        assert len(schema.reading_history) == 1
    
    def test_book_status_enum(self):
        """Тест enum статусов"""
        from app.schemas import RecommendationResponse
        
        response = RecommendationResponse(
            success=True,
            data=[],
            error=None,
            model_used="test"
        )
        assert response.success is True
