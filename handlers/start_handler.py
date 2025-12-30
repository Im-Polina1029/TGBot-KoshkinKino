# ОБРАБОТЧИК КОМАНДЫ /start
# РЕГИСТРИРУЕТ ПОЛЬЗОВАТЕЛЯ И ПОКАЗЫВАЕТ ГЛАВНОЕ МЕНЮ

from telegram import Update
from telegram.ext import ContextTypes
from database.models import add_user_if_not_exists
from utils.keyboards import main_menu_keyboard


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    # Добавляем пользователя в базу (теперь с first_name)
    add_user_if_not_exists(user.id, user.first_name)

    # Показываем главное меню
    keyboard = main_menu_keyboard()
    await update.message.reply_text(
        f"Привет, {user.first_name}! 👋\nВыбери тему фильма:",
        reply_markup=keyboard
    )