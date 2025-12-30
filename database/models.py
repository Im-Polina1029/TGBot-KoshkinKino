# МОДЕЛИ ДАННЫХ И ФУНКЦИИ ДЛЯ РАБОТЫ С БАЗОЙ ДАННЫХ
from database.db_connection import get_db_connection
def get_all_genres():
    """Возвращает список всех жанров из таблицы genres"""
    conn = get_db_connection()
    genres = conn.execute(
        "SELECT id_genre, title FROM genres"
    ).fetchall()
    conn.close()
    return genres

def get_films_by_genre(genre_id):
    """Обновленная - может фильмы без темы"""
    conn = get_db_connection()
    films = conn.execute(
        "SELECT id_film, title FROM films WHERE id_genre = ? AND (id_theme IS NULL OR id_theme = '')",
        (genre_id,)
    ).fetchall()
    conn.close()
    return films

def get_film_details(film_id):
    """Обновленная функция - возвращает также тему"""
    conn = get_db_connection()
    film = conn.execute('''
        SELECT f.*, g.title as genre_name, t.title as theme_name 
        FROM films f 
        LEFT JOIN genres g ON f.id_genre = g.id_genre
        LEFT JOIN themes t ON f.id_theme = t.id_theme
        WHERE f.id_film = ?
    ''', (film_id,)).fetchone()
    conn.close()
    return film

def add_user_if_not_exists(user_id, first_name):
    """Добавляет пользователя если его нет"""
    conn = get_db_connection()
    conn.execute(
        "INSERT OR IGNORE INTO users (id_user, first_name, registration_date) VALUES (?, ?, datetime('now'))",
        (user_id, first_name)
    )
    conn.commit()
    conn.close()

def add_to_watched(user_id, film_id):
    """Добавляет фильм в просмотренные"""
    conn = get_db_connection()
    # Удаляем из избранного если был там (чтобы не было дублирования)
    conn.execute(
        "DELETE FROM favourite_films WHERE id_user = ? AND id_film = ?",
        (user_id, film_id)
    )
    # Добавляем в просмотренные
    conn.execute(
        "INSERT OR IGNORE INTO watched_films (id_user, id_film) VALUES (?, ?)",
        (user_id, film_id)
    )
    conn.commit()
    conn.close()

def add_to_favourites(user_id, film_id):
    """Добавляет фильм в избранное"""
    conn = get_db_connection()
    # Удаляем из просмотренных если был там
    conn.execute(
        "DELETE FROM watched_films WHERE id_user = ? AND id_film = ?",
        (user_id, film_id)
    )
    # Добавляем в избранное
    conn.execute(
        "INSERT OR IGNORE INTO favourite_films (id_user, id_film) VALUES (?, ?)",
        (user_id, film_id)
    )
    conn.commit()
    conn.close()

def remove_from_favourites(user_id, film_id):
    """Удаляет фильм из избранного"""
    conn = get_db_connection()
    conn.execute(
        "DELETE FROM favourite_films WHERE id_user = ? AND id_film = ?",
        (user_id, film_id)
    )
    conn.commit()
    conn.close()

def get_watched_films(user_id):
    """Получает просмотренные фильмы пользователя"""
    conn = get_db_connection()
    films = conn.execute('''
        SELECT f.id_film, f.title, f.description, g.title as genre_name, f.image
        FROM films f 
        JOIN watched_films wf ON f.id_film = wf.id_film 
        JOIN genres g ON f.id_genre = g.id_genre
        WHERE wf.id_user = ?
    ''', (user_id,)).fetchall()
    conn.close()
    return films

def get_favourite_films(user_id):
    """Получает избранные фильмы пользователя"""
    conn = get_db_connection()
    films = conn.execute('''
        SELECT f.id_film, f.title, f.description, g.title as genre_name, f.image
        FROM films f 
        JOIN favourite_films ff ON f.id_film = ff.id_film 
        JOIN genres g ON f.id_genre = g.id_genre
        WHERE ff.id_user = ?
    ''', (user_id,)).fetchall()
    conn.close()
    return films

def is_film_in_favourites(user_id, film_id):
    """Проверяет, есть ли фильм в избранном у пользователя"""
    conn = get_db_connection()
    result = conn.execute(
        "SELECT 1 FROM favourite_films WHERE id_user = ? AND id_film = ?",
        (user_id, film_id)
    ).fetchone()
    conn.close()
    return result is not None

def is_film_watched(user_id, film_id):
    conn = get_db_connection()
    result = conn.execute(
        "SELECT 1 FROM watched_films WHERE id_user = ? AND id_film = ?",
        (user_id, film_id)
    ).fetchone()
    conn.close()
    return result is not None

def remove_from_watched(user_id, film_id):
    conn = get_db_connection()
    conn.execute(
        "DELETE FROM watched_films WHERE id_user = ? AND id_film = ?",
        (user_id, film_id)
    )
    conn.commit()
    conn.close()

def get_themes_by_genre(genre_id):
    """Возвращает список тем для жанра"""
    conn = get_db_connection()
    themes = conn.execute(
        "SELECT id_theme, title FROM themes WHERE id_genre = ?",
        (genre_id,)
    ).fetchall()
    conn.close()
    return themes

def get_films_by_theme(theme_id):
    """Получает фильмы по ID темы"""
    conn = get_db_connection()
    films = conn.execute(
        "SELECT id_film, title FROM films WHERE id_theme = ?",
        (theme_id,)
    ).fetchall()
    conn.close()
    return films

