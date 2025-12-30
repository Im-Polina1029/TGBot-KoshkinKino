from telegram import Update
from telegram.ext import ContextTypes
from database.models import get_themes_by_genre, get_films_by_theme, get_all_genres
from utils.keyboards import themes_keyboard, films_by_theme_keyboard


async def theme_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает выбор темы внутри жанра"""
    query = update.callback_query
    await query.answer()

    # Формат: theme_жанрID_темаID
    parts = query.data.split("_")
    genre_id = int(parts[1])

    if len(parts) > 2:
        # Показываем фильмы темы: theme_X_Y
        theme_id = int(parts[2])
        await show_theme_films(query, genre_id, theme_id)
    else:
        # Показываем список тем: theme_X
        await show_genre_themes(query, genre_id)


async def show_genre_themes(query, genre_id):
    """Показывает список тем для выбранного жанра"""
    themes = get_themes_by_genre(genre_id)

    if not themes:
        # Если тем нет - сразу показываем фильмы жанра
        from handlers.genre_handler import show_genre_films
        await show_genre_films(query, genre_id)
        return

    keyboard = themes_keyboard(themes, genre_id)

    # Получаем название жанра
    all_genres = get_all_genres()
    genre_name = next((g['title'] for g in all_genres if g['id_genre'] == genre_id), f"Жанр {genre_id}")

    # ИСПРАВЛЕНИЕ: отправляем новое сообщение, не редактируем старое
    try:
        await query.message.delete()  # Удаляем старое сообщение
    except:
        pass  # Если не получилось удалить - не страшно

    await query.message.chat.send_message(
        text=f"🎭 Выбери тему в жанре '{genre_name}':",
        reply_markup=keyboard
    )


async def show_theme_films(query, genre_id, theme_id):
    """Показывает фильмы выбранной темы"""
    films = get_films_by_theme(theme_id)

    if not films:
        # Получаем название темы
        themes = get_themes_by_genre(genre_id)
        theme_name = next((t['title'] for t in themes if t['id_theme'] == theme_id), f"Тема {theme_id}")

        # ИСПРАВЛЕНИЕ: отправляем новое сообщение
        try:
            await query.message.delete()
        except:
            pass

        await query.message.chat.send_message(
            text=f"В теме '{theme_name}' пока нет фильмов. 😔",
            reply_markup=films_by_theme_keyboard([], genre_id, theme_id)
        )
        return

    keyboard = films_by_theme_keyboard(films, genre_id, theme_id)

    # Получаем название темы
    themes = get_themes_by_genre(genre_id)
    theme_name = next((t['title'] for t in themes if t['id_theme'] == theme_id), f"Тема {theme_id}")

    # ИСПРАВЛЕНИЕ: отправляем новое сообщение
    try:
        await query.message.delete()
    except:
        pass

    await query.message.chat.send_message(
        text=f"🎬 Фильмы в теме '{theme_name}':",
        reply_markup=keyboard
    )