# РАБОТА С ПОЛЬЗОВАТЕЛЬСКИМИ СПИСКАМИ: ИЗБРАННОЕ И ПРОСМОТРЕНО
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.models import get_favourite_films, get_watched_films
from utils.keyboards import main_menu_keyboard


async def user_lists_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data

    print(f"📋 Обрабатывается callback_data = {data}")

    if data == "my_favorites":
        await show_user_list(query, user_id, "favorites", "⭐ Избранное")
    elif data == "my_watched":
        await show_user_list(query, user_id, "watched", "✅ Просмотрено")
    elif data == "back_to_genres":
        await show_main_menu(query)
    else:
        # Если callback_data не распознан, показываем главное меню
        await show_main_menu(query)


async def show_user_list(query, user_id, list_type, list_name):
    """Показывает список фильмов пользователя"""
    if list_type == "favorites":
        films = get_favourite_films(user_id)
    else:  # watched
        films = get_watched_films(user_id)

    if not films:
        # Создаем клавиатуру с кнопкой Назад
        keyboard = [
            [InlineKeyboardButton("◀️ Назад", callback_data=f"back_from_{list_type}")]
        ]
        await query.edit_message_text(
            text=f"В '{list_name}' пока нет фильмов. 📭",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    # Создаем клавиатуру с фильмами и кнопкой Назад
    keyboard = []
    for film in films:
        keyboard.append([
            InlineKeyboardButton(film['title'], callback_data=f"film_{film['id_film']}")
        ])

    # Добавляем кнопку Назад
    keyboard.append([
        InlineKeyboardButton("◀️ Назад", callback_data=f"back_from_{list_type}")
    ])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        text=f"🎬 Твой список '{list_name}':",
        reply_markup=reply_markup
    )


async def show_main_menu(query):
    """Показывает главное меню"""
    keyboard = main_menu_keyboard()
    await query.edit_message_text(
        text="Выбери жанр фильма:",
        reply_markup=keyboard
    )