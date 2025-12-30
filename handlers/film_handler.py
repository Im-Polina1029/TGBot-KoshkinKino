import os
from telegram import Update
from telegram.ext import ContextTypes
from database.models import (
    get_film_details,
    add_to_favourites,
    add_to_watched,
    remove_from_favourites,
    remove_from_watched,
    add_user_if_not_exists
)
from utils.keyboards import film_actions_keyboard
from handlers.genre_handler import show_genre_films

async def film_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id
    first_name = query.from_user.first_name

    add_user_if_not_exists(user_id, first_name)

    if data.startswith("film_"):
        film_id = int(data.replace("film_", ""))
        await show_film_details(query, film_id, user_id)



    elif data.startswith("action_"):

        parts = data.split("_")

        film_id = int(parts[1])

        action = "_".join(parts[2:])  # собираем remove_favorite, remove_watched и т.д.

        if action == "favorite":

            add_to_favourites(user_id, film_id)

        elif action == "remove_favorite":

            remove_from_favourites(user_id, film_id)

        elif action == "watched":

            add_to_watched(user_id, film_id)

        elif action == "remove_watched":

            remove_from_watched(user_id, film_id)

        await show_film_details(query, film_id, user_id, show_confirmation=True, action=action)


async def show_film_details(query, film_id, user_id, show_confirmation=False, action=None):
    film = get_film_details(film_id)
    if film is None:
        await query.edit_message_text("❌ Фильм не найден.")
        return

    # Преобразуем Row в словарь
    film_dict = dict(film) if film else {}

    # Подтверждение действия
    confirmation_text = ""
    if show_confirmation:
        if action == "favorite":
            confirmation_text = "✅ Добавлено в ⭐ Избранное!\n\n"
        elif action == "remove_favorite":
            confirmation_text = "❌ Удалено из ⭐ Избранного!\n\n"
        elif action == "watched":
            confirmation_text = "✅ Добавлено в ✅ Просмотрено!\n\n"
        elif action == "remove_watched":
            confirmation_text = "🔄 Удалено из ✅ Просмотрено!\n\n"

    # Собираем текст
    text = f"{confirmation_text}🎬 <b>{film_dict.get('title', 'Без названия')}</b>\n\n"
    text += f"{film_dict.get('description', 'Нет описания')}\n\n"
    text += f"🎭 <b>Жанр:</b> {film_dict.get('genre_name', 'Неизвестно')}"

    # Добавляем тему если есть
    if film_dict.get('theme_name'):
        text += f"\n📂 <b>Тема:</b> {film_dict.get('theme_name')}"

    # Клавиатура
    keyboard = film_actions_keyboard(film_id, film_dict.get('id_genre'), user_id)

    # Фото
    image_filename = film_dict.get('image')
    if image_filename and image_filename.lower() != "none":
        image_path = os.path.join("images", "films", image_filename)
        if os.path.exists(image_path):
            try:
                await query.message.chat.send_photo(
                    photo=open(image_path, "rb"),
                    caption=text,
                    parse_mode="HTML",
                    reply_markup=keyboard
                )
                try:
                    await query.message.delete()
                except:
                    pass
                return
            except Exception as e:
                print(f"❌ Ошибка при отправке фото: {e}")

    # Если фото нет
    await query.edit_message_text(
        text=text,
        parse_mode="HTML",
        reply_markup=keyboard
    )
