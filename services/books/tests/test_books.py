"""
Tests for Books Service

Запуск: pytest tests/test_books.py -v

Примечание: Тесты используют SQLite в памяти и не требуют PostgreSQL.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
from app.database import Base, get_db
from app.models import Book, BookStatus, Reservation


# Тестовая база данных SQLite в памяти
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture
def engine():
    """Создание тестового движка БД"""
    return create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False}
    )


@pytest.fixture
def db_session(engine):
    """Создание тестовой сессии БД"""
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = Session()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


class TestBookModel:
    """Тесты модели Book"""
    
    def test_create_book(self, db_session):
        """Тест создания книги"""
        book = Book(
            title="Test Book",
            author="Test Author",
            genre="Fiction",
            isbn="1234567890"
        )
        db_session.add(book)
        db_session.commit()
        db_session.refresh(book)
        
        assert book.id is not None
        assert book.title == "Test Book"
        assert book.status == BookStatus.AVAILABLE
    
    def test_book_status_enum(self, db_session):
        """Тест статусов книги"""
        book = Book(title="Book", author="Author", status=BookStatus.RESERVED)
        db_session.add(book)
        db_session.commit()
        
        assert book.status == BookStatus.RESERVED
        assert book.status.value == "reserved"
    
    def test_get_available_books(self, db_session):
        """Тест получения доступных книг"""
        book1 = Book(title="Available Book", author="Author", status=BookStatus.AVAILABLE)
        book2 = Book(title="Reserved Book", author="Author", status=BookStatus.RESERVED)
        db_session.add_all([book1, book2])
        db_session.commit()
        
        available = db_session.query(Book).filter(Book.status == BookStatus.AVAILABLE).all()
        assert len(available) == 1
        assert available[0].title == "Available Book"
    
    def test_filter_books_by_author(self, db_session):
        """Тест фильтрации по автору"""
        book1 = Book(title="Book 1", author="Author A")
        book2 = Book(title="Book 2", author="Author B")
        db_session.add_all([book1, book2])
        db_session.commit()
        
        filtered = db_session.query(Book).filter(Book.author == "Author A").all()
        assert len(filtered) == 1
    
    def test_filter_books_by_genre(self, db_session):
        """Тест фильтрации по жанру"""
        book1 = Book(title="Sci-Fi Book", author="Author", genre="Sci-Fi")
        book2 = Book(title="Fantasy Book", author="Author", genre="Fantasy")
        db_session.add_all([book1, book2])
        db_session.commit()
        
        scifi = db_session.query(Book).filter(Book.genre == "Sci-Fi").all()
        assert len(scifi) == 1


class TestReservationModel:
    """Тесты модели Reservation"""
    
    def test_create_reservation(self, db_session):
        """Тест создания бронирования"""
        book = Book(title="Reservable Book", author="Author")
        db_session.add(book)
        db_session.commit()
        
        reservation = Reservation(
            user_id=123,
            book_id=book.id,
            status="active"
        )
        db_session.add(reservation)
        db_session.commit()
        db_session.refresh(reservation)
        
        assert reservation.id is not None
        assert reservation.user_id == 123
        assert reservation.status == "active"
    
    def test_reservation_expires_at(self, db_session):
        """Тест срока действия бронирования"""
        book = Book(title="Book", author="Author")
        db_session.add(book)
        db_session.commit()
        
        expires = datetime.utcnow() + timedelta(days=7)
        reservation = Reservation(
            user_id=1,
            book_id=book.id,
            expires_at=expires
        )
        db_session.add(reservation)
        db_session.commit()
        
        assert reservation.expires_at is not None
    
    def test_return_book(self, db_session):
        """Тест возврата книги"""
        book = Book(title="Book", author="Author", status=BookStatus.RESERVED)
        db_session.add(book)
        db_session.commit()
        
        reservation = Reservation(user_id=1, book_id=book.id, status="active")
        db_session.add(reservation)
        db_session.commit()
        
        # Возврат книги
        reservation.status = "completed"
        reservation.returned_at = datetime.utcnow()
        book.status = BookStatus.AVAILABLE
        db_session.commit()
        
        assert reservation.status == "completed"
        assert book.status == BookStatus.AVAILABLE
    
    def test_cancel_reservation(self, db_session):
        """Тест отмены бронирования"""
        book = Book(title="Book", author="Author", status=BookStatus.RESERVED)
        db_session.add(book)
        db_session.commit()
        
        reservation = Reservation(user_id=1, book_id=book.id, status="active")
        db_session.add(reservation)
        db_session.commit()
        
        # Отмена
        reservation.status = "cancelled"
        book.status = BookStatus.AVAILABLE
        db_session.commit()
        
        assert reservation.status == "cancelled"


class TestBookSchemas:
    """Тесты Pydantic схем"""
    
    def test_book_create_schema(self):
        """Тест схемы создания книги"""
        from app.schemas import BookCreate
        
        schema = BookCreate(
            title="Schema Book",
            author="Schema Author",
            genre="Fiction"
        )
        assert schema.title == "Schema Book"
        assert schema.author == "Schema Author"
    
    def test_book_status_enum_schema(self):
        """Тест схемы статуса книги"""
        from app.schemas import BookStatusEnum
        
        assert BookStatusEnum.AVAILABLE.value == "available"
        assert BookStatusEnum.RESERVED.value == "reserved"


class TestHealthCheck:
    """Тесты health check"""
    
    def test_health_endpoint(self):
        """Тест health эндпоинта"""
        from app.main import app
        assert app.title == "Books Service"
        assert app.version == "1.0.0"
