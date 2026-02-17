from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db, Base, engine
from app.models import Book, BookStatus, Reservation
from app.schemas import (
    BookCreate, BookResponse, BookUpdate,
    ReservationCreate, ReservationResponse
)


app = FastAPI(
    title="Books Service",
    description="Микросервис управления книгами и бронированиями BookBot",
    version="1.0.0"
)


@app.on_event("startup")
async def startup_event():
    """Создание таблиц при запуске"""
    Base.metadata.create_all(bind=engine)


# ============ Книги ============

@app.post("/books", response_model=BookResponse, status_code=201)
def create_book(book: BookCreate, db: Session = Depends(get_db)):
    """Создать новую книгу"""
    if book.isbn:
        existing = db.query(Book).filter(Book.isbn == book.isbn).first()
        if existing:
            raise HTTPException(status_code=400, detail="Book with this ISBN already exists")
    
    new_book = Book(**book.model_dump())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book


@app.get("/books", response_model=List[BookResponse])
def get_books(
    skip: int = 0,
    limit: int = 100,
    genre: Optional[str] = None,
    author: Optional[str] = None,
    status: Optional[BookStatus] = None,
    db: Session = Depends(get_db)
):
    """Получить список книг с фильтрами"""
    query = db.query(Book)
    
    if genre:
        query = query.filter(Book.genre.ilike(f"%{genre}%"))
    if author:
        query = query.filter(Book.author.ilike(f"%{author}%"))
    if status:
        query = query.filter(Book.status == status)
    
    books = query.offset(skip).limit(limit).all()
    return books


@app.get("/books/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Получить книгу по ID"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.put("/books/{book_id}", response_model=BookResponse)
def update_book(book_id: int, book_update: BookUpdate, db: Session = Depends(get_db)):
    """Обновить данные книги"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    
    update_data = book_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(book, key, value)
    
    db.commit()
    db.refresh(book)
    return book


@app.delete("/books/{book_id}", status_code=204)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    """Удалить книгу"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    
    db.delete(book)
    db.commit()
    return None


# ============ Бронирования ============

@app.post("/reservations", response_model=ReservationResponse, status_code=201)
def create_reservation(reservation: ReservationCreate, db: Session = Depends(get_db)):
    """Забронировать книгу"""
    # Проверяем существование книги
    book = db.query(Book).filter(Book.id == reservation.book_id).first()
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Проверяем доступность
    if book.status != BookStatus.AVAILABLE:
        raise HTTPException(
            status_code=400,
            detail=f"Book is not available. Current status: {book.status.value}"
        )
    
    # Проверяем активные бронирования пользователя
    existing = db.query(Reservation).filter(
        Reservation.user_id == reservation.user_id,
        Reservation.status == "active"
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="User already has an active reservation"
        )
    
    # Создаём бронирование
    new_reservation = Reservation(
        **reservation.model_dump(),
        expires_at=datetime.utcnow() + timedelta(days=7)  # 7 дней на бронь
    )
    db.add(new_reservation)
    
    # Обновляем статус книги
    book.status = BookStatus.RESERVED
    db.commit()
    db.refresh(new_reservation)
    return new_reservation


@app.get("/reservations", response_model=List[ReservationResponse])
def get_reservations(
    user_id: Optional[int] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Получить список бронирований"""
    query = db.query(Reservation)
    
    if user_id:
        query = query.filter(Reservation.user_id == user_id)
    if status:
        query = query.filter(Reservation.status == status)
    
    reservations = query.offset(skip).limit(limit).all()
    return reservations


@app.get("/reservations/{reservation_id}", response_model=ReservationResponse)
def get_reservation(reservation_id: int, db: Session = Depends(get_db)):
    """Получить бронирование по ID"""
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return reservation


@app.post("/reservations/{reservation_id}/cancel", response_model=ReservationResponse)
def cancel_reservation(reservation_id: int, db: Session = Depends(get_db)):
    """Отменить бронирование"""
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    reservation.status = "cancelled"
    
    # Возвращаем книгу в доступные
    book = db.query(Book).filter(Book.id == reservation.book_id).first()
    if book:
        book.status = BookStatus.AVAILABLE
    
    db.commit()
    db.refresh(reservation)
    return reservation


@app.post("/reservations/{reservation_id}/return", response_model=ReservationResponse)
def return_book(reservation_id: int, db: Session = Depends(get_db)):
    """Вернуть книгу"""
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    reservation.status = "completed"
    reservation.returned_at = datetime.utcnow()
    
    # Возвращаем книгу в доступные
    book = db.query(Book).filter(Book.id == reservation.book_id).first()
    if book:
        book.status = BookStatus.AVAILABLE
    
    db.commit()
    db.refresh(reservation)
    return reservation


@app.get("/health")
def health_check():
    """Проверка работоспособности сервиса"""
    return {"status": "healthy", "service": "books"}
