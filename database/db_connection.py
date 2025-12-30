# УПРАВЛЕНИЕ ПОДКЛЮЧЕНИЕМ К БД.
# СОЗДАНИЕ ТАБЛИЦ ПРИ ИНИЦИАЛИЗАЦИИ
import sqlite3
import os
from config.settings import DB_PATH


def get_db_connection():
    """Подключение к существующей базе данных"""
    # Проверяем существование файла БД
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"База данных не найдена по пути: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def check_tables_exist():
    """Проверяем, что все таблицы существуют - ВЕРСИЯ БЕЗ УЧЕТА РЕГИСТРА"""
    conn = get_db_connection()

    try:
        # Получаем ВСЕ таблицы из базы
        result = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()

        # Преобразуем в список названий таблиц в нижнем регистре
        existing_tables = [row['name'].lower() for row in result]
        print(f"🔍 Найдены таблицы: {existing_tables}")

        return existing_tables

    except Exception as e:
        print(f"❌ Ошибка при проверке таблиц: {e}")
        return []
    finally:
        conn.close()
