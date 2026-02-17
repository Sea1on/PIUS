from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class BookStatusEnum(str, Enum):
    """Статус книги"""
    AVAILABLE = "available"
    RESERVED = "reserved"
    ISSUED = "issued"
    MAINTENANCE = "maintenance"


class BookBase(BaseModel):
    """Базовая схема книги"""
    title: str = Field(..., description="Название книги")
    author: str = Field(..., description="Автор")
    genre: Optional[str] = Field(None, description="Жанр")
    description: Optional[str] = Field(None, description="Описание")
    isbn: Optional[str] = Field(None, description="ISBN")
    publication_year: Optional[int] = Field(None, description="Год издания")
    cover_image_url: Optional[str] = Field(None, description="URL обложки")


class BookCreate(BookBase):
    """Схема для создания книги"""
    pass


class BookResponse(BookBase):
    """Схема ответа с книгой"""
    id: int
    status: BookStatusEnum = BookStatusEnum.AVAILABLE
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class BookUpdate(BaseModel):
    """Схема для обновления книги"""
    title: Optional[str] = None
    author: Optional[str] = None
    genre: Optional[str] = None
    description: Optional[str] = None
    status: Optional[BookStatusEnum] = None
    cover_image_url: Optional[str] = None


class ReservationBase(BaseModel):
    """Базовая схема бронирования"""
    user_id: int = Field(..., description="ID пользователя")
    book_id: int = Field(..., description="ID книги")
    notes: Optional[str] = Field(None, description="Заметки")


class ReservationCreate(ReservationBase):
    """Схема для создания бронирования"""
    pass


class ReservationResponse(ReservationBase):
    """Схема ответа с бронированием"""
    id: int
    status: str
    reserved_at: datetime
    expires_at: Optional[datetime] = None
    returned_at: Optional[datetime] = None

    class Config:
        from_attributes = True
