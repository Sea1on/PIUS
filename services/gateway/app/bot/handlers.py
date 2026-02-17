import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from app.config import get_settings
from app.services import get_service_client

logger = logging.getLogger(__name__)

settings = get_settings()
bot = Bot(token=settings.telegram_bot_token)
dp = Dispatcher()
service_client = get_service_client()


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Основная клавиатура бота"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Каталог книг"), KeyboardButton(text="🔍 Поиск с ИИ")],
            [KeyboardButton(text="📖 Мои брони"), KeyboardButton(text="👤 Профиль")],
            [KeyboardButton(text="ℹ️ Помощь")]
        ],
        resize_keyboard=True
    )
    return keyboard


def get_book_inline_keyboard(book_id: int) -> InlineKeyboardMarkup:
    """Клавиатура для книги"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📌 Забронировать", callback_data=f"reserve_{book_id}")],
            [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_catalog")]
        ]
    )
    return keyboard


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Обработчик команды /start"""
    telegram_id = str(message.from_user.id)
    username = message.from_user.username
    first_name = message.from_user.first_name
    
    # Пытаемся найти или создать пользователя
    try:
        user = await service_client.get_user_by_telegram(telegram_id)
        greeting = f"С возвращением, {user.get('first_name', first_name)}! 📚"
    except Exception:
        # Создаём нового пользователя
        try:
            user = await service_client.create_user({
                "telegram_id": telegram_id,
                "username": username,
                "first_name": first_name
            })
            greeting = f"Добро пожаловать в BookBot, {first_name}! 🎉"
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            greeting = f"Привет, {first_name}! 📚"
    
    await message.answer(
        f"{greeting}\n\n"
        f"Я помогу вам найти и забронировать книгу в библиотеке.\n"
        f"Используйте кнопки ниже или команды:\n"
        f"• /catalog — показать книги\n"
        f"• /search — поиск с ИИ\n"
        f"• /my_books — мои брони\n"
        f"• /help — помощь",
        reply_markup=get_main_keyboard()
    )


@dp.message(Command("catalog"))
@dp.message(lambda message: message.text == "📚 Каталог книг")
async def show_catalog(message: types.Message):
    """Показать каталог книг"""
    try:
        books = await service_client.get_books(limit=10)
        
        if not books:
            await message.answer("📭 Каталог пока пуст. Заходите позже!")
            return
        
        text = "📚 **Доступные книги:**\n\n"
        for book in books[:5]:
            status_emoji = "✅" if book.get("status") == "available" else "❌"
            text += f"{status_emoji} **{book['title']}**\n"
            text += f"   Автор: {book['author']}\n"
            text += f"   Жанр: {book.get('genre', 'Не указан')}\n\n"
        
        if len(books) > 5:
            text += f"... и ещё {len(books) - 5} книг\n"
        
        await message.answer(text, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error showing catalog: {e}")
        await message.answer("😕 Произошла ошибка при загрузке каталога")


@dp.message(Command("search"))
@dp.message(lambda message: message.text == "🔍 Поиск с ИИ")
async def ai_search(message: types.Message):
    """ИИ-поиск книг"""
    await message.answer(
        "🤖 **ИИ-помощник по подбору книг**\n\n"
        "Опишите, какую книгу вы хотите найти:\n"
        "• Любимый жанр\n"
        "• Атмосфера (например, 'мрачная', 'весёлая')\n"
        "• Темы (например, 'космос', 'детектив')\n"
        "• Или просто расскажите о своих предпочтениях\n\n"
        "Отправьте сообщение с описанием, и я подберу книги!",
        parse_mode="Markdown"
    )


@dp.message(Command("my_books"))
@dp.message(lambda message: message.text == "📖 Мои брони")
async def show_my_books(message: types.Message):
    """Показать бронирования пользователя"""
    telegram_id = str(message.from_user.id)
    
    try:
        user = await service_client.get_user_by_telegram(telegram_id)
        user_id = user["id"]
        
        reservations = await service_client.get_user_reservations(user_id)
        
        if not reservations:
            await message.answer("📭 У вас пока нет активных бронирований")
            return
        
        text = "📖 **Ваши бронирования:**\n\n"
        for res in reservations:
            if res.get("status") == "active":
                book = await service_client.get_book(res["book_id"])
                text += f"📚 **{book['title']}**\n"
                text += f"   Автор: {book['author']}\n"
                text += f"   Забронировано: {res['reserved_at'][:10]}\n"
                text += f"   Действует до: {res.get('expires_at', 'N/A')[:10] if res.get('expires_at') else 'N/A'}\n\n"
        
        await message.answer(text, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error showing reservations: {e}")
        await message.answer("😕 Произошла ошибка при загрузке бронирований")


@dp.message(Command("profile"))
@dp.message(lambda message: message.text == "👤 Профиль")
async def show_profile(message: types.Message):
    """Показать профиль пользователя"""
    telegram_id = str(message.from_user.id)
    
    try:
        user = await service_client.get_user_by_telegram(telegram_id)
        
        text = "👤 **Ваш профиль:**\n\n"
        text += f"ID: `{user['telegram_id']}`\n"
        text += f"Имя: {user.get('first_name', 'Не указано')}\n"
        text += f"Username: @{user.get('username', 'Не указано')}\n"
        text += f"В системе с: {user['created_at'][:10]}\n"
        
        await message.answer(text, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error showing profile: {e}")
        await message.answer("😕 Произошла ошибка при загрузке профиля")


@dp.message(Command("help"))
@dp.message(lambda message: message.text == "ℹ️ Помощь")
async def show_help(message: types.Message):
    """Показать справку"""
    help_text = """
📚 **BookBot — Помощь**

**Команды:**
• /start — Начать работу
• /catalog — Показать каталог книг
• /search — ИИ-подбор книги
• /my_books — Мои бронирования
• /profile — Мой профиль
• /help — Эта справка

**Как забронировать книгу:**
1. Откройте каталог
2. Выберите книгу
3. Нажмите "Забронировать"

**Как найти книгу с ИИ:**
1. Нажмите "Поиск с ИИ"
2. Опишите предпочтения
3. Получите рекомендации

📧 Поддержка: создайте issue в репозитории
"""
    await message.answer(help_text, parse_mode="Markdown")


@dp.callback_query(lambda callback: callback.data.startswith("reserve_"))
async def handle_reserve(callback: types.CallbackQuery):
    """Обработчик бронирования книги"""
    book_id = int(callback.data.split("_")[1])
    telegram_id = str(callback.from_user.id)
    
    try:
        user = await service_client.get_user_by_telegram(telegram_id)
        user_id = user["id"]
        
        reservation = await service_client.create_reservation(user_id, book_id)
        
        book = await service_client.get_book(book_id)
        
        await callback.message.answer(
            f"✅ **Книга забронирована!**\n\n"
            f"📚 {book['title']}\n"
            f"Автор: {book['author']}\n\n"
            f"Бронь действительна 7 дней.\n"
            f"Не забудьте вернуть книгу вовремя!",
            parse_mode="Markdown"
        )
        
    except Exception as e:
        logger.error(f"Error creating reservation: {e}")
        await callback.message.answer(
            "😕 Не удалось забронировать книгу. "
            "Возможно, она уже забронирована или выдана."
        )
    
    await callback.answer()


@dp.callback_query(lambda callback: callback.data == "back_to_catalog")
async def handle_back(callback: types.CallbackQuery):
    """Возврат в каталог"""
    await show_catalog(callback.message)
    await callback.answer()


@dp.message()
async def handle_ai_search_input(message: types.Message):
    """Обработчик ввода для ИИ-поиска"""
    # Проверяем, был ли запрос на поиск с ИИ ранее
    # Для простоты — обрабатываем любой текст как запрос к ИИ
    user_input = message.text
    
    if len(user_input) < 5:
        await message.answer("🤔 Пожалуйста, опишите ваши предпочтения подробнее")
        return
    
    await message.answer("🤖 ИИ подбирает книги для вас... Подождите немного ⏳")
    
    try:
        result = await service_client.get_recommendations(preferences=user_input, limit=5)
        
        if not result.get("success") or not result.get("data"):
            await message.answer("😕 Не удалось получить рекомендации. Попробуйте ещё раз.")
            return
        
        text = "🤖 **ИИ-рекомендации для вас:**\n\n"
        for i, rec in enumerate(result["data"], 1):
            text += f"{i}. **{rec.get('title', 'Без названия')}**\n"
            text += f"   Автор: {rec.get('author', 'Неизвестно')}\n"
            text += f"   Жанр: {rec.get('genre', 'Не указан')}\n"
            text += f"   {rec.get('description', '')}\n"
            text += f"   💡 {rec.get('reason', '')}\n\n"
        
        await message.answer(text, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error in AI search: {e}")
        await message.answer("😕 Произошла ошибка при поиске. Попробуйте ещё раз.")


async def start_bot():
    """Запуск бота"""
    await dp.start_polling(bot)


async def stop_bot():
    """Остановка бота"""
    await bot.session.close()
