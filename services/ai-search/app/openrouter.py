import os
import httpx
from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class OpenRouterClient:
    """Клиент для работы с OpenRouter API"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY", "")
        self.model = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3-8b-instruct")
        self.base_url = "https://openrouter.ai/api/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/bookbot",
            "X-Title": "BookBot AI Search"
        }
    
    async def get_recommendations(
        self,
        preferences: str,
        limit: int = 5
    ) -> Dict[str, Any]:
        """
        Получить рекомендации книг на основе предпочтений пользователя
        
        Args:
            preferences: Описание предпочтений (например, "люблю фантастику про космос")
            limit: Максимальное количество рекомендаций
        
        Returns:
            Словарь с рекомендациями
        """
        prompt = f"""Ты — библиотечный ассистент, помогающий подобрать книги для чтения.
        
Пользователь ищет книгу со следующими предпочтениями:
"{preferences}"

Порекомендуй до {limit} книг, которые могут понравиться пользователю.
Для каждой книги укажи:
1. Название
2. Автор
3. Жанр
4. Краткое описание (1-2 предложения)
5. Почему эта книга подходит под запрос

Ответь в формате JSON:
{{
    "recommendations": [
        {{
            "title": "Название книги",
            "author": "Автор",
            "genre": "Жанр",
            "description": "Краткое описание",
            "reason": "Почему подходит"
        }}
    ]
}}

Ответ должен быть ТОЛЬКО в формате JSON, без дополнительного текста."""

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=self.headers,
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "Ты полезный библиотечный ассистент. Отвечай только в формате JSON."},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 1500
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                content = data["choices"][0]["message"]["content"]
                # Парсим JSON из ответа
                import json
                recommendations = json.loads(content)
                
                return {
                    "success": True,
                    "data": recommendations.get("recommendations", []),
                    "model_used": self.model
                }
        
        except httpx.HTTPError as e:
            return {
                "success": False,
                "error": f"API error: {str(e)}",
                "data": []
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Error: {str(e)}",
                "data": []
            }
    
    async def analyze_preferences(
        self,
        reading_history: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Проанализировать предпочтения пользователя на основе истории чтений
        
        Args:
            reading_history: Список прочитанных книг с оценками
        
        Returns:
            Анализ предпочтений
        """
        history_str = "\n".join([
            f"- {book.get('title', '')} by {book.get('author', '')} "
            f"(genre: {book.get('genre', '')}, rating: {book.get('rating', 'N/A')})"
            for book in reading_history
        ])
        
        prompt = f"""Проанализируй предпочтения читателя на основе истории чтений:

{history_str}

Определи:
1. Любимые жанры
2. Предпочитаемых авторов
3. Общие паттерны (например, "предпочитает сложные сюжеты", "любит короткие рассказы")
4. Рекомендации по направлениям для дальнейшего чтения

Ответь в формате JSON:
{{
    "favorite_genres": ["жанр1", "жанр2"],
    "favorite_authors": ["автор1", "автор2"],
    "patterns": ["паттерн1", "паттерн2"],
    "suggestions": ["предложение1", "предложение2"]
}}

Ответ должен быть ТОЛЬКО в формате JSON."""

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=self.headers,
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "Ты аналитик читательских предпочтений. Отвечай только в формате JSON."},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.5,
                        "max_tokens": 1000
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                content = data["choices"][0]["message"]["content"]
                import json
                analysis = json.loads(content)
                
                return {
                    "success": True,
                    "data": analysis,
                    "model_used": self.model
                }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"Error: {str(e)}",
                "data": {}
            }
    
    async def search_books_by_description(
        self,
        description: str,
        limit: int = 5
    ) -> Dict[str, Any]:
        """
        Поиск книг по описанию сюжета/атмосферы
        
        Args:
            description: Описание того, что ищет пользователь
            limit: Максимальное количество результатов
        
        Returns:
            Список подходящих книг
        """
        prompt = f"""Пользователь ищет книгу с таким описанием:
"{description}"

Подбери до {limit} книг, которые соответствуют этому описанию.
Это могут быть книги с похожим сюжетом, атмосферой, темами.

Для каждой книги укажи:
1. Название
2. Автор
3. Жанр
4. Краткое описание
5. Почему подходит под запрос

Ответь в формате JSON:
{{
    "books": [
        {{
            "title": "Название",
            "author": "Автор",
            "genre": "Жанр",
            "description": "Описание",
            "match_reason": "Почему подходит"
        }}
    ]
}}

Ответ должен быть ТОЛЬКО в формате JSON."""

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=self.headers,
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "Ты эксперт по поиску книг. Отвечай только в формате JSON."},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 1500
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                content = data["choices"][0]["message"]["content"]
                import json
                result = json.loads(content)
                
                return {
                    "success": True,
                    "data": result.get("books", []),
                    "model_used": self.model
                }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"Error: {str(e)}",
                "data": []
            }
