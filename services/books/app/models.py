from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.database import Base


class BookStatus(enum.Enum):
    """Статус книги"""
    AVAILABLE = "available"
    RESERVED = "reserved"
    ISSUED = "issued"
    MAINTENANCE = "maintenance"


class Book(Base):
    """Модель книги"""
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    genre = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    isbn = Column(String, unique=True, nullable=True)
    publication_year = Column(Integer, nullable=True)
    status = Column(Enum(BookStatus), default=BookStatus.AVAILABLE)
    cover_image_url = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Связь с бронированиями
    reservations = relationship("Reservation", back_populates="book")


class Reservation(Base):
    """Модель бронирования книги"""
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)  # ID из users сервиса
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    status = Column(String, default="active")  # active, completed, cancelled
    reserved_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=True)
    returned_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)

    # Связь с книгой
    book = relationship("Book", back_populates="reservations")
