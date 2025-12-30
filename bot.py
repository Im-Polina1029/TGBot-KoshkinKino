import logging
from telegram import Update  # ← ДОБАВЬ ЭТО
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes  # ← И ContextTypes

from config.settings import TOKEN
from database.db_connection import check_tables_exist
from handlers.start_handler import start
from handlers.genre_handler import genre_handler
from handlers.film_handler import film_handler
from handlers.user_lists_handler import user_lists_handler
from handlers.back_handler import back_handler
from handlers.theme_handler import theme_handler  # ← Если ещё нет

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)


def main():
    print("🔧 Проверяем базу данных...")

    # Проверяем существование таблиц вместо создания
    try:
        existing_tables = check_tables_exist()
        required_tables = ['users', 'films', 'watched_films', 'genres', 'favourite_films', 'themes']  # Добавил themes

        missing_tables = set(required_tables) - set(existing_tables)
        if missing_tables:
            print(f"❌ Отсутствуют таблицы: {missing_tables}")
            print("Создайте таблицы в DBeaver!")
            return

        print("✅ База данных готова к работе!")

    except Exception as e:
        print(f"❌ Ошибка при проверке БД: {e}")
        return

    print("🔧 Создаем приложение...")
    # Создаем приложение
    application = Application.builder().token(TOKEN).build()

    # 1. ОТЛАДОЧНЫЙ ОБРАБОТЧИК
    async def debug_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        if query:
            print(f"🔍 DEBUG CALLBACK: '{query.data}'")
        # НЕ возвращаем ничего - обработка продолжится

    # ПРАВИЛЬНЫЙ ПОРЯДОК ОБРАБОТЧИКОВ:


    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(back_handler, pattern="^back_"))
    application.add_handler(CallbackQueryHandler(user_lists_handler, pattern="^(my_favorites|my_watched)$"))
    application.add_handler(CallbackQueryHandler(theme_handler, pattern="^theme_"))
    application.add_handler(CallbackQueryHandler(genre_handler, pattern="^genre_"))
    application.add_handler(CallbackQueryHandler(film_handler, pattern="^(film_|action_)"))

    # Запускаем бота
    print("🎉 Бот запущен!")
    application.run_polling()


if __name__ == '__main__':
    main()