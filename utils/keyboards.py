from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from database.models import get_all_genres, is_film_watched, is_film_in_favourites

def main_menu_keyboard():
    """Главное меню с жанрами и списками пользователя"""
    genres = get_all_genres()
    keyboard = []

    # Кнопки жанров 2 колонки
    for i in range(0, len(genres), 2):
        row = [InlineKeyboardButton(genres[i]['title'], callback_data=f"genre_{genres[i]['id_genre']}")]
        if i + 1 < len(genres):
            row.append(InlineKeyboardButton(genres[i+1]['title'], callback_data=f"genre_{genres[i+1]['id_genre']}"))
        keyboard.append(row)

    # Списки пользователя
    keyboard.append([
        InlineKeyboardButton("⭐ Избранное", callback_data="my_favorites"),
        InlineKeyboardButton("✅ Просмотрено", callback_data="my_watched")
    ])
    return InlineKeyboardMarkup(keyboard)


def films_keyboard(films, genre_id):
    keyboard = [[InlineKeyboardButton(film['title'], callback_data=f"film_{film['id_film']}")] for film in films]
    keyboard.append([InlineKeyboardButton("◀️ Назад", callback_data="back_to_main")])
    return InlineKeyboardMarkup(keyboard)


def film_actions_keyboard(film_id, genre_id, user_id):
    from database.models import is_film_in_favourites, is_film_watched, get_film_details

    film = get_film_details(film_id)

    # Получаем тему фильма
    theme_id = None
    if film and "id_theme" in film.keys():
        theme_id = film["id_theme"]

    is_favorite = is_film_in_favourites(user_id, film_id)
    is_watched = is_film_watched(user_id, film_id)

    buttons = []

    # Избранное
    if is_favorite:
        buttons.append(
            [InlineKeyboardButton("❌ Удалить из избранного", callback_data=f"action_{film_id}_remove_favorite")])
    else:
        buttons.append([InlineKeyboardButton("⭐ В избранное", callback_data=f"action_{film_id}_favorite")])

    # Просмотрено
    if is_watched:
        buttons.append(
            [InlineKeyboardButton("🔄 Убрать из просмотренного", callback_data=f"action_{film_id}_remove_watched")])
    else:
        buttons.append([InlineKeyboardButton("✅ В просмотрено", callback_data=f"action_{film_id}_watched")])

    # Навигация
    nav_buttons = []

    if theme_id:
        # ИЗМЕНЕНИЕ: "К фильмам" вместо "К теме"
        nav_buttons.append(InlineKeyboardButton("🎬 К фильмам", callback_data=f"theme_{genre_id}_{theme_id}"))
    else:
        # Фильм без темы - показываем "К фильмам жанра"
        nav_buttons.append(InlineKeyboardButton("🎬 Все фильмы", callback_data=f"back_to_films_{genre_id}"))

    # Остальные кнопки
    nav_buttons.append(InlineKeyboardButton("◀️ К темам", callback_data=f"theme_{genre_id}"))
    nav_buttons.append(InlineKeyboardButton("🏠 Главная", callback_data="back_to_main"))

    buttons.append(nav_buttons)

    return InlineKeyboardMarkup(buttons)

def themes_keyboard(themes, genre_id):
    """Клавиатура со списком тем жанра"""
    keyboard = []
    for theme in themes:
        keyboard.append([
            InlineKeyboardButton(theme['title'], callback_data=f"theme_{genre_id}_{theme['id_theme']}")
        ])

    # Кнопка "Все фильмы жанра" (фильмы без темы)
    keyboard.append([InlineKeyboardButton("🎬 Все фильмы жанра", callback_data=f"genre_{genre_id}")])

    # Кнопка Назад в главное меню
    keyboard.append([InlineKeyboardButton("◀️ Назад", callback_data="back_to_main")])

    return InlineKeyboardMarkup(keyboard)


def films_by_theme_keyboard(films, genre_id, theme_id):
    """Клавиатура со списком фильмов темы"""
    keyboard = []
    for film in films:
        keyboard.append([
            InlineKeyboardButton(film['title'], callback_data=f"film_{film['id_film']}")
        ])

    # ИСПРАВЛЕНИЕ: "К темам" вместо "К фильмам"
    keyboard.append([
        InlineKeyboardButton("◀️ К темам", callback_data=f"theme_{genre_id}"),
        InlineKeyboardButton("🏠 Главная", callback_data="back_to_main")
    ])

    return InlineKeyboardMarkup(keyboard)

