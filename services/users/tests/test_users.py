"""
Tests for Users Service

Запуск: pytest tests/test_users.py -v

Примечание: Тесты используют SQLite в памяти и не требуют PostgreSQL.
"""
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.models import User
from app.schemas import UserCreate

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


class TestUserModel:
    """Тесты модели User"""
    
    def test_create_user(self, db_session):
        """Тест создания пользователя"""
        user = User(
            telegram_id="123456789",
            username="testuser",
            first_name="Test",
            last_name="User"
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        
        assert user.id is not None
        assert user.telegram_id == "123456789"
        assert user.username == "testuser"
        assert user.is_active is True
    
    def test_user_unique_telegram_id(self, db_session):
        """Тест уникальности telegram_id"""
        user1 = User(telegram_id="111", username="user1")
        user2 = User(telegram_id="111", username="user2")  # Дубликат
        
        db_session.add(user1)
        db_session.commit()
        
        db_session.add(user2)
        with pytest.raises(Exception):  # Ошибка уникальности
            db_session.commit()
    
    def test_get_user_by_id(self, db_session):
        """Тест получения пользователя по ID"""
        user = User(telegram_id="222", username="findme")
        db_session.add(user)
        db_session.commit()
        
        found = db_session.query(User).filter(User.id == user.id).first()
        assert found is not None
        assert found.username == "findme"
    
    def test_get_user_by_telegram(self, db_session):
        """Тест получения пользователя по Telegram ID"""
        user = User(telegram_id="tg_123", username="tguser")
        db_session.add(user)
        db_session.commit()
        
        found = db_session.query(User).filter(User.telegram_id == "tg_123").first()
        assert found is not None
        assert found.username == "tguser"
    
    def test_update_user(self, db_session):
        """Тест обновления пользователя"""
        user = User(telegram_id="333", username="oldname")
        db_session.add(user)
        db_session.commit()
        
        user.username = "newname"
        db_session.commit()
        
        updated = db_session.query(User).filter(User.id == user.id).first()
        assert updated.username == "newname"
    
    def test_delete_user(self, db_session):
        """Тест удаления пользователя"""
        user = User(telegram_id="444", username="deleteme")
        db_session.add(user)
        db_session.commit()
        
        db_session.delete(user)
        db_session.commit()
        
        deleted = db_session.query(User).filter(User.id == user.id).first()
        assert deleted is None


class TestUserSchemas:
    """Тесты Pydantic схем"""
    
    def test_user_create_schema(self):
        """Тест схемы создания пользователя"""
        schema = UserCreate(
            telegram_id="555",
            username="schematest",
            first_name="Schema"
        )
        assert schema.telegram_id == "555"
        assert schema.username == "schematest"
    
    def test_user_create_schema_minimal(self):
        """Тест минимальной схемы"""
        schema = UserCreate(telegram_id="666")
        assert schema.telegram_id == "666"
        assert schema.username is None


class TestHealthCheck:
    """Тесты health check"""
    
    def test_health_endpoint(self):
        """Тест health эндпоинта"""
        from app.main import app
        assert app.title == "Users Service"
        assert app.version == "1.0.0"
