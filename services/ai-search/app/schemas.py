from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class RecommendationRequest(BaseModel):
    """Запрос на получение рекомендаций"""
    preferences: str = Field(..., description="Описание предпочтений пользователя")
    limit: int = Field(default=5, ge=1, le=20, description="Максимум рекомендаций")


class AnalyzePreferencesRequest(BaseModel):
    """Запрос на анализ предпочтений"""
    reading_history: List[Dict[str, Any]] = Field(
        ...,
        description="История прочитанных книг"
    )


class SearchByDescriptionRequest(BaseModel):
    """Запрос на поиск по описанию"""
    description: str = Field(..., description="Описание желаемой книги")
    limit: int = Field(default=5, ge=1, le=20, description="Максимум результатов")


class RecommendationResponse(BaseModel):
    """Ответ с рекомендациями"""
    success: bool
    data: List[Dict[str, Any]]
    error: Optional[str] = None
    model_used: Optional[str] = None


class AnalysisResponse(BaseModel):
    """Ответ с анализом предпочтений"""
    success: bool
    data: Dict[str, Any]
    error: Optional[str] = None
    model_used: Optional[str] = None
