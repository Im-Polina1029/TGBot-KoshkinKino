from telegram import Update
from telegram.ext import ContextTypes
from utils.keyboards import main_menu_keyboard  # ← Убедись что есть этот импорт!
from handlers.genre_handler import show_genre_films
from handlers.theme_handler import show_theme_films


async def back_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id

    print(f"🔍 Back handler received: {data}")  # Отладка

    if data in ["back_to_main", "back_to_genres"]:
        # Убедись что функция импортирована
        keyboard = main_menu_keyboard()

        # Удаляем старое сообщение и отправляем новое (как в theme_handler)
        try:
            await query.message.delete()
        except:
            pass

        await query.message.chat.send_message(
            text="Выбери жанр фильма:",
            reply_markup=keyboard
        )

    elif data.startswith("back_to_films_"):
        # Возврат к фильмам жанра (без темы)
        genre_id = int(data.replace("back_to_films_", ""))

        from database.models import get_films_by_genre, get_all_genres
        films = get_films_by_genre(genre_id)

        if not films:
            all_genres = get_all_genres()
            genre_name = next((g['title'] for g in all_genres if g['id_genre'] == genre_id), f"Жанр {genre_id}")

            # Удаляем старое сообщение
            try:
                await query.message.delete()
            except:
                pass

            keyboard = main_menu_keyboard()
            await query.message.chat.send_message(
                text=f"🎭 В жанре '{genre_name}' все фильмы распределены по темам.\n\nВыбери тему или другой жанр:",
                reply_markup=keyboard
            )
        else:
            from handlers.genre_handler import show_genre_films
            await show_genre_films(query, genre_id)

    elif data.startswith("theme_"):
        parts = data.split("_")
        genre_id = int(parts[1])

        if len(parts) > 2:
            # theme_X_Y - возврат к фильмам темы
            theme_id = int(parts[2])
            await show_theme_films(query, genre_id, theme_id)
        else:
            # theme_X - возврат к списку тем
            from handlers.theme_handler import show_genre_themes
            await show_genre_themes(query, genre_id)

    elif data in ["back_from_favorites", "back_from_watched"]:
        keyboard = main_menu_keyboard()

        # Удаляем старое сообщение
        try:
            await query.message.delete()
        except:
            pass

        await query.message.chat.send_message(
            text="Выбери жанр фильма:",
            reply_markup=keyboard
        )