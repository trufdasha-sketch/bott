import os
import json
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
from collections import defaultdict

# Загружаем базу пользователей (файл должен лежать рядом с bot.py)
with open("users.json", "r", encoding="utf-8") as f:
    user_db = json.load(f)  # username: ФИО

# Словарь: thread_id → set(usernames)
comment_tracking = defaultdict(set)
TRIGGER_WORD = "счет"

async def handle_comment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.from_user:
        return

    username = msg.from_user.username
    thread_id = msg.message_thread_id  # ID поста, к которому написан комментарий

    if thread_id is None:
        return  # Не комментарий к посту

    # Сохраняем автора комментария
    if username:
        comment_tracking[thread_id].add(username)

    # Обработка ключевого слова "счет"
    if msg.text and msg.text.strip().lower() == TRIGGER_WORD:
        # Добавим и этого пользователя в счёт
        comment_tracking[thread_id].add(username)

        # Формируем ответ по базе
        result_lines = []
        for uname, fullname in user_db.items():
            value = 1 if uname in comment_tracking[thread_id] else 0
            result_lines.append(f"{fullname}: {value}")

        await msg.reply_text("\n".join(result_lines))


if __name__ == "__main__":
    # Берем токен из переменной окружения TELEGRAM_TOKEN
    TOKEN = os.getenv("TELEGRAM_TOKEN")
    if not TOKEN:
        raise ValueError("Нет TELEGRAM_TOKEN. Добавь его в переменные окружения Railway!")

    app = ApplicationBuilder().token(TOKEN).build()

    # Ловим все сообщения в комментариях (где есть message_thread_id)
    app.add_handler(MessageHandler(filters.ALL, handle_comment))

    print("Бот запущен и отслеживает комментарии...")
    app.run_polling()
