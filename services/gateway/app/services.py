import httpx
from functools import lru_cache
from app.config import get_settings


class ServiceClient:
    """Клиент для взаимодействия с микросервисами"""
    
    def __init__(self):
        settings = get_settings()
        self.users_url = settings.users_service_url
        self.books_url = settings.books_service_url
        self.ai_search_url = settings.ai_search_service_url
        self.timeout = httpx.Timeout(30.0)
    
    async def request(
        self,
        method: str,
        service: str,
        path: str,
        **kwargs
    ) -> dict:
        """Выполнить запрос к микросервису"""
        base_url = getattr(self, f"{service}_url")
        url = f"{base_url}{path}"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
    
    # ========== Users Service ==========
    
    async def get_user(self, user_id: int) -> dict:
        """Получить пользователя по ID"""
        return await self.request("GET", "users", f"/users/{user_id}")
    
    async def get_user_by_telegram(self, telegram_id: str) -> dict:
        """Получить пользователя по Telegram ID"""
        return await self.request("GET", "users", f"/users/telegram/{telegram_id}")
    
    async def create_user(self, data: dict) -> dict:
        """Создать пользователя"""
        return await self.request("POST", "users", "/users", json=data)
    
    # ========== Books Service ==========
    
    async def get_books(
        self,
        skip: int = 0,
        limit: int = 20,
        genre: str = None,
        author: str = None
    ) -> list:
        """Получить список книг"""
        params = {"skip": skip, "limit": limit}
        if genre:
            params["genre"] = genre
        if author:
            params["author"] = author
        
        return await self.request("GET", "books", "/books", params=params)
    
    async def get_book(self, book_id: int) -> dict:
        """Получить книгу по ID"""
        return await self.request("GET", "books", f"/books/{book_id}")
    
    async def create_reservation(self, user_id: int, book_id: int) -> dict:
        """Создать бронирование"""
        return await self.request(
            "POST",
            "books",
            "/reservations",
            json={"user_id": user_id, "book_id": book_id}
        )
    
    async def get_user_reservations(self, user_id: int) -> list:
        """Получить бронирования пользователя"""
        return await self.request(
            "GET",
            "books",
            f"/reservations?user_id={user_id}"
        )
    
    # ========== AI Search Service ==========
    
    async def get_recommendations(self, preferences: str, limit: int = 5) -> dict:
        """Получить ИИ-рекомендации"""
        return await self.request(
            "POST",
            "ai-search",
            "/recommend",
            json={"preferences": preferences, "limit": limit}
        )
    
    async def analyze_preferences(self, reading_history: list) -> dict:
        """Анализ предпочтений"""
        return await self.request(
            "POST",
            "ai-search",
            "/analyze",
            json={"reading_history": reading_history}
        )


@lru_cache()
def get_service_client() -> ServiceClient:
    """Получить кэшированный клиент сервисов"""
    return ServiceClient()
