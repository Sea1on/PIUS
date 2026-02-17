.PHONY: help build up down logs test lint format clean install-hooks

# Цвета для вывода
GREEN := \033[0;32m
YELLOW := \033[0;33m
NC := \033[0m

help: ## Показать справку
	@echo "$(GREEN)BookBot — Makefile Commands$(NC)"
	@echo "================================"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'

install-hooks: ## Установить pre-commit hooks
	@echo "$(YELLOW)Установка pre-commit hooks...$(NC)"
	pip install pre-commit
	pre-commit install
	@echo "$(GREEN)Готово!$(NC)"

build: ## Собрать Docker-контейнеры
	@echo "$(YELLOW)Сборка контейнеров...$(NC)"
	docker-compose build

up: ## Запустить все сервисы
	@echo "$(YELLOW)Запуск сервисов...$(NC)"
	docker-compose up -d
	@echo "$(GREEN)Сервисы запущены!$(NC)"
	@echo "Gateway: http://localhost:8000"
	@echo "Users:   http://localhost:8001"
	@echo "Books:   http://localhost:8002"
	@echo "AI:      http://localhost:8003"

up-build: ## Собрать и запустить
	@echo "$(YELLOW)Сборка и запуск...$(NC)"
	docker-compose up --build -d

down: ## Остановить все сервисы
	@echo "$(YELLOW)Остановка сервисов...$(NC)"
	docker-compose down

logs: ## Показать логи всех сервисов
	docker-compose logs -f

logs-gateway: ## Показать логи gateway
	docker-compose logs -f gateway

logs-users: ## Показать логи users
	docker-compose logs -f users

logs-books: ## Показать логи books
	docker-compose logs -f books

logs-ai: ## Показать логи ai-search
	docker-compose logs -f ai-search

test: ## Запустить тесты во всех сервисах
	@echo "$(YELLOW)Запуск тестов...$(NC)"
	@echo "\n=== Users Service ==="
	cd services/users && pytest -v
	@echo "\n=== Books Service ==="
	cd services/books && pytest -v
	@echo "\n=== AI Search Service ==="
	cd services/ai-search && pytest -v
	@echo "\n=== Gateway Service ==="
	cd services/gateway && pytest -v
	@echo "\n$(GREEN)Все тесты завершены!$(NC)"

test-users: ## Запустить тесты users сервиса
	cd services/users && pytest -v

test-books: ## Запустить тесты books сервиса
	cd services/books && pytest -v

test-ai: ## Запустить тесты ai-search сервиса
	cd services/ai-search && pytest -v

test-gateway: ## Запустить тесты gateway сервиса
	cd services/gateway && pytest -v

lint: ## Запустить линтеры
	@echo "$(YELLOW)Запуск ruff...$(NC)"
	ruff check .

lint-fix: ## Запустить линтеры с автофиксом
	@echo "$(YELLOW)Запуск ruff с автофиксом...$(NC)"
	ruff check --fix .

format: ## Запустить black formatter
	@echo "$(YELLOW)Запуск black...$(NC)"
	black .

format-check: ## Проверить форматирование black
	@echo "$(YELLOW)Проверка форматирования...$(NC)"
	black --check .

install-dev: ## Установить зависимости для разработки
	@echo "$(YELLOW)Установка зависимостей...$(NC)"
	pip install ruff black pytest pytest-asyncio httpx pre-commit
	@echo "$(GREEN)Готово!$(NC)"

clean: ## Очистить кэш и артефакты
	@echo "$(YELLOW)Очистка...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	find . -type d -name "htmlcov" -exec rm -rf {} +
	find . -type f -name ".coverage" -delete
	find . -type f -name "*.pyc" -delete
	@echo "$(GREEN)Очистка завершена!$(NC)"

docker-clean: ## Очистить Docker артефакты
	@echo "$(YELLOW)Очистка Docker...$(NC)"
	docker-compose down -v
	docker system prune -f
	@echo "$(GREEN)Готово!$(NC)"

health: ## Проверить здоровье сервисов
	@echo "$(YELLOW)Проверка сервисов...$(NC)"
	@echo "\nGateway:"
	curl -s http://localhost:8000/health || echo "❌ Не доступен"
	@echo "\nUsers:"
	curl -s http://localhost:8001/health || echo "❌ Не доступен"
	@echo "\nBooks:"
	curl -s http://localhost:8002/health || echo "❌ Не доступен"
	@echo "\nAI Search:"
	curl -s http://localhost:8003/health || echo "❌ Не доступен"
	@echo ""

setup: ## Первичная настройка проекта
	@echo "$(YELLOW)Настройка проекта...$(NC)"
	cp -n .env.example .env || true
	$(MAKE) install-hooks
	$(MAKE) install-dev
	@echo "$(GREEN)Настройка завершена!$(NC)"
	@echo "$(YELLOW)Не забудьте настроить .env файл!$(NC)"
