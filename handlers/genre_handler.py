# ОБРАБАТЫВАЕТ ВЫБОР ЖАНРА
# ПОКАЗЫВАЕТ СПИСОК ФИЛЬМОВ ВЫБРАННОГО ЖАНРА

from telegram import Update
from telegram.ext import ContextTypes
from database.models import get_films_by_genre, get_all_genres
from utils.keyboards import films_keyboard
from telegram.error import BadRequest


async def genre_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает выбор жанра"""
    query = update.callback_query
    await query.answer()

    genre_id = int(query.data.replace("genre_", ""))
    print(f"🎭 Обрабатывается жанр ID: {genre_id}")

    # ВМЕСТО показа фильмов - показываем темы этого жанра!
    from handlers.theme_handler import show_genre_themes
    await show_genre_themes(query, genre_id)


async def show_genre_films(query, genre_id):
    films = get_films_by_genre(genre_id)

    all_genres = get_all_genres()
    genre_name = next((g['title'] for g in all_genres if g['id_genre'] == genre_id), f"Жанр {genre_id}")

    keyboard = films_keyboard(films, genre_id)

    text = (
        f"🎬 Фильмы в жанре '{genre_name}':"
        if films else
        f"В жанре '{genre_name}' пока нет фильмов. 😔"
    )

    try:
        # ПРОБУЕМ отредактировать (если сообщение текстовое - получится)
        await query.edit_message_text(text=text, reply_markup=keyboard, parse_mode="HTML")
    except BadRequest:
        # ЕСЛИ сообщение было с фото → его редактировать нельзя!
        # Тогда просто удаляем и отправляем новое сообщение.
        try:
            if query.message:
                await query.message.delete()
                await query.message.chat.send_message(
                    text=text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
        except Exception as e:
            print(f"❌ Ошибка при показе жанра после удаления media: {e}")