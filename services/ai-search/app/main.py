from fastapi import FastAPI, HTTPException

from app.openrouter import OpenRouterClient
from app.schemas import (
    AnalyzePreferencesRequest,
    RecommendationRequest,
    RecommendationResponse,
    AnalysisResponse,
    SearchByDescriptionRequest,
)

app = FastAPI(
    title="AI Search Service",
    description="Микросервис ИИ-рекомендаций книг BookBot (OpenRouter)",
    version="1.0.0"
)

client = OpenRouterClient()


@app.post("/recommend", response_model=RecommendationResponse)
async def get_recommendations(request: RecommendationRequest):
    """
    Получить рекомендации книг на основе предпочтений пользователя
    
    **preferences:** Описание того, что пользователь хочет прочитать
    (жанр, атмосфера, темы, любимые авторы и т.д.)
    
    **limit:** Максимальное количество рекомендаций (1-20)
    """
    result = await client.get_recommendations(
        preferences=request.preferences,
        limit=request.limit
    )
    
    if not result["success"] and not result["data"]:
        raise HTTPException(status_code=500, detail=result.get("error", "Unknown error"))
    
    return RecommendationResponse(**result)


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_preferences(request: AnalyzePreferencesRequest):
    """
    Проанализировать предпочтения пользователя на основе истории чтений
    
    **reading_history:** Список объектов с полями:
    - title: название книги
    - author: автор
    - genre: жанр
    - rating: оценка (опционально)
    
    Возвращает:
    - favorite_genres: любимые жанры
    - favorite_authors: любимые авторы
    - patterns: паттерны в выборе книг
    - suggestions: предложения для дальнейшего чтения
    """
    result = await client.analyze_preferences(
        reading_history=request.reading_history
    )
    
    if not result["success"] and not result["data"]:
        raise HTTPException(status_code=500, detail=result.get("error", "Unknown error"))
    
    return AnalysisResponse(**result)


@app.post("/search")
async def search_by_description(request: SearchByDescriptionRequest):
    """
    Поиск книг по описанию сюжета или атмосферы
    
    **description:** Описание того, что пользователь хочет найти
    
    **limit:** Максимальное количество результатов (1-20)
    """
    result = await client.search_books_by_description(
        description=request.description,
        limit=request.limit
    )
    
    if not result["success"] and not result["data"]:
        raise HTTPException(status_code=500, detail=result.get("error", "Unknown error"))
    
    return result


@app.get("/health")
async def health_check():
    """Проверка работоспособности сервиса"""
    api_key_configured = bool(client.api_key)
    return {
        "status": "healthy",
        "service": "ai-search",
        "api_key_configured": api_key_configured,
        "model": client.model
    }


@app.get("/models")
async def list_models():
    """Получить информацию о используемой модели"""
    return {
        "current_model": client.model,
        "provider": "OpenRouter"
    }
