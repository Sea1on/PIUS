# BookBot — Telegram-бот для бронирования книг с ИИ-рекомендациями

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 📖 Описание

**BookBot** — это микросервисное headless-приложение (REST API) для бронирования книг в библиотеке через Telegram-бота с использованием ИИ для подбора книг по предпочтениям пользователя.

### Основные возможности

- 📚 **Каталог книг** — просмотр доступных книг в библиотеке
- 🔍 **ИИ-поиск** — подбор книг на основе описания предпочтений (OpenRouter API)
- 📌 **Бронирование** — возможность забронировать книгу на 7 дней
- 📖 **История броней** — просмотр активных и завершённых бронирований
- 👤 **Профиль** — информация о пользователе

---

## 🏗 Архитектура

### Микросервисы

```
┌─────────────────────────────────────────────────────────┐
│              Telegram Bot + API Gateway                 │
│                     (Port 8000)                         │
└─────────────────────────────────────────────────────────┘
              │              │              │
              ▼              ▼              ▼
     ┌──────────┐    ┌──────────┐    ┌──────────────┐
     │  Users   │    │  Books   │    │  AI Search   │
     │ :8001    │    │ :8002    │    │   :8003      │
     └──────────┘    └──────────┘    └──────────────┘
          │               │                 │
          ▼               ▼                 ▼
     ┌──────────┐    ┌──────────┐    ┌──────────────┐
     │PostgreSQL│    │PostgreSQL│    │  OpenRouter  │
     │          │    │          │    │    API       │
     └──────────┘    └──────────┘    └──────────────┘
```

### Сервисы

| Сервис | Порт | Назначение |
|--------|------|------------|
| **gateway** | 8000 | API Gateway + Telegram Bot (aiogram) |
| **users** | 8001 | Управление пользователями |
| **books** | 8002 | Каталог книг и бронирования |
| **ai-search** | 8003 | ИИ-рекомендации (OpenRouter) |

### Технологии

| Компонент | Технология |
|-----------|------------|
| Backend | Python 3.11, FastAPI |
| Telegram Bot | aiogram 3.x |
| Database | PostgreSQL 15 |
| Cache | Redis 7 |
| AI | OpenRouter API (LLM) |
| ORM | SQLAlchemy 2.0 |
| Linter | ruff |
| Formatter | black |
| Tests | pytest |
| Containerization | Docker, docker-compose |

### Внешние зависимости

- **OpenRouter API** — https://openrouter.ai (ИИ-модели для рекомендаций)
- **Telegram Bot API** — https://core.telegram.org/bots/api

---

## 🚀 Запуск

### Требования

- Docker и docker-compose
- Python 3.11+ (для локального запуска)
- Telegram Bot Token (от @BotFather)
- OpenRouter API Key (от https://openrouter.ai)

### Способ 1: Docker Compose (рекомендуется)

```bash
# 1. Клонировать репозиторий
git clone <repository-url>
cd PIUS

# 2. Создать файл окружения
cp .env.example .env

# 3. Настроить переменные в .env
# - TELEGRAM_BOT_TOKEN (получить у @BotFather)
# - OPENROUTER_API_KEY (получить на openrouter.ai)

# 4. Запустить все сервисы
docker-compose up --build

# 5. Проверить работу
# Gateway: http://localhost:8000
# Users:   http://localhost:8001/health
# Books:   http://localhost:8002/health
# AI:      http://localhost:8003/health
```

### Способ 2: Локальный запуск (без Docker)

```bash
# 1. Установить зависимости для каждого сервиса
cd services/users && pip install -r requirements.txt
cd ../books && pip install -r requirements.txt
cd ../ai-search && pip install -r requirements.txt
cd ../gateway && pip install -r requirements.txt

# 2. Запустить PostgreSQL и Redis
# (например, через Docker)
docker-compose up db redis

# 3. Запустить сервисы в отдельных терминалах
cd services/users && uvicorn app.main:app --port 8001
cd services/books && uvicorn app.main:app --port 8002
cd services/ai-search && uvicorn app.main:app --port 8003
cd services/gateway && uvicorn app.main:app --port 8000
```

---

## 🔐 Переменные окружения

Создайте файл `.env` на основе `.env.example`:

```env
# PostgreSQL
POSTGRES_USER=bookbot
POSTGRES_PASSWORD=secret123
POSTGRES_DB=bookbot

# Telegram Bot (получить у @BotFather)
TELEGRAM_BOT_TOKEN=your_bot_token_here

# OpenRouter API (получить на https://openrouter.ai)
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=meta-llama/llama-3-8b-instruct

# Redis
REDIS_URL=redis://redis:6379/0

# Service URLs
USERS_SERVICE_URL=http://users:8001
BOOKS_SERVICE_URL=http://books:8002
AI_SEARCH_SERVICE_URL=http://ai-search:8003
```

---

## 📡 API Документация

### Swagger UI

После запуска каждый сервис предоставляет Swagger-документацию:

- **Gateway:** http://localhost:8000/docs
- **Users:** http://localhost:8001/docs
- **Books:** http://localhost:8002/docs
- **AI Search:** http://localhost:8003/docs

### Основные эндпоинты

#### Users Service (`/api/v1/users`)

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| POST | `/users` | Создать пользователя |
| GET | `/users` | Список пользователей |
| GET | `/users/{id}` | Получить пользователя по ID |
| GET | `/users/telegram/{tg_id}` | Получить по Telegram ID |
| PUT | `/users/{id}` | Обновить пользователя |
| DELETE | `/users/{id}` | Удалить пользователя |

#### Books Service (`/api/v1/books`)

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| POST | `/books` | Создать книгу |
| GET | `/books` | Список книг (фильтры: genre, author, status) |
| GET | `/books/{id}` | Получить книгу по ID |
| PUT | `/books/{id}` | Обновить книгу |
| DELETE | `/books/{id}` | Удалить книгу |
| POST | `/reservations` | Забронировать книгу |
| GET | `/reservations` | Список бронирований |
| POST | `/reservations/{id}/cancel` | Отменить бронь |
| POST | `/reservations/{id}/return` | Вернуть книгу |

#### AI Search Service (`/api/v1/ai`)

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| POST | `/recommend` | Получить рекомендации по предпочтениям |
| POST | `/analyze` | Анализ предпочтений по истории чтений |
| POST | `/search` | Поиск книг по описанию |

---

## 🧪 Тестирование

### Запуск тестов

```bash
# Установить зависимости для тестов
pip install pytest pytest-asyncio httpx

# Запустить тесты для каждого сервиса
cd services/users && pytest
cd ../books && pytest
cd ../ai-search && pytest
cd ../gateway && pytest
```

### Покрытие тестами

- **users:** тесты CRUD операций, валидации
- **books:** тесты книг, бронирований, статусов
- **ai-search:** тесты API, мокирование OpenRouter
- **gateway:** тесты эндпоинтов

---

## 📋 Команды Telegram-бота

| Команда | Описание |
|---------|----------|
| `/start` | Начать работу, регистрация |
| `/catalog` | Показать каталог книг |
| `/search` | ИИ-подбор книги |
| `/my_books` | Мои бронирования |
| `/profile` | Профиль пользователя |
| `/help` | Справка по командам |

---

## 🛠 Разработка

### Установка pre-commit hooks

```bash
# Установить pre-commit
pip install pre-commit

# Инициализировать hooks
pre-commit install

# Запустить линтеры вручную
pre-commit run --all-files
```

### Линтеры и форматтеры

Проект использует:

- **ruff** — линтер (быстрее flake8)
- **black** — форматтер кода
- **pre-commit** — автоматический запуск перед коммитом

```bash
# Запустить ruff
ruff check .

# Запустить black
black .

# Автофикс
ruff check --fix .
black .
```

---

## 📁 Структура проекта

```
PIUS/
├── services/
│   ├── gateway/           # API Gateway + Telegram Bot
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── services.py
│   │   │   └── bot/
│   │   │       └── handlers.py
│   │   ├── tests/
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── users/             # Users Service
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   └── database.py
│   │   ├── tests/
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── books/             # Books Service
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   └── database.py
│   │   ├── tests/
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   └── ai-search/         # AI Search Service
│       ├── app/
│       │   ├── main.py
│       │   ├── openrouter.py
│       │   └── schemas.py
│       ├── tests/
│       ├── Dockerfile
│       └── requirements.txt
├── docker-compose.yml
├── .env.example
├── .pre-commit-config.yaml
├── pyproject.toml
└── README.md
```

---

## 👥 Авторы и контакты

- **Разработчик:** Команда BookBot
- **GitHub:** [Issues](https://github.com/your-repo/issues)
- **Документация API:** https://docs.ensi.tech/guidelines/api

---

## 📝 Лицензия

MIT License

---

## ✅ Соответствие требованиям ТЗ

| Требование | Статус |
|------------|--------|
| Линтеры (ruff) | ✅ |
| Code Style Fixer (black) | ✅ |
| Unit-тесты (pytest) | ✅ |
| Git hooks (pre-commit) | ✅ |
| README.md | ✅ |
| API Design Guide | ✅ |
| Docker-compose | ✅ |
| Микросервисная архитектура | ✅ (4 сервиса) |
