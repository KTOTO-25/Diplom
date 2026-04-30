import requests
import time
import importlib
import json
import os
from dotenv import load_dotenv
import voice
import ai
import scheduler
import send_message

load_dotenv()
TOKEN = os.getenv('TOKEN')

URL = f'https://api.telegram.org/bot{TOKEN}'

if os.path.exists("user_settings.json"):
    with open("user_settings.json", "r", encoding="utf-8") as f:
        settings = json.load(f)
else:
    settings = {}

# Загрузка/создание файла напоминаний
if os.path.exists("reminders.json"):
    with open("reminders.json", "r", encoding="utf-8") as f:
        reminders = json.load(f)
else:
    reminders = {}

with open("bot.log", "w", encoding="utf-8") as f:
    f.write("=== Лог работы бота ===\n")

send_message.URL = URL
last_update_id = 0
print('Бот запущен. Жду сообщений...')

while True:
    try:
        data = requests.get(URL + f'/getUpdates?offset={str(last_update_id)}').json()
        for update in data.get('result', []):
            last_update_id = update['update_id'] + 1
            chat_id = update["message"]["chat"]["id"]
            send_message.chat_id = chat_id

            # Инициализация формата ответа по умолчанию
            if str(chat_id) not in settings:
                settings[str(chat_id)] = "text"  # "текст" или "гс"

            if 'message' in update and 'text' in update['message']:
                user_text = update['message']['text']
                with open("bot.log", "a", encoding="utf-8") as f:
                    f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Пользователь написал: {user_text}\n")

                if user_text == "/text" or user_text == "/audio":
                    settings[str(chat_id)] = user_text[1:]
                    send_message.settings = settings
                    with open("user_settings.json", "w", encoding="utf-8") as f:
                        json.dump(settings, f, ensure_ascii=False, indent=4)
                    if settings[str(chat_id)] == "text":
                        bot_response = 'Ответ теперь в виде текста'
                        send_message.bot_response = bot_response
                        importlib.reload(send_message)
                    else:
                        bot_response = 'Ответ теперь в виде голосового сообщения'
                        send_message.bot_response = bot_response
                        importlib.reload(send_message)
                    continue

                elif user_text in ["/once", "/daily", "/weekly"]:
                    mode = user_text[1:]
                    bot_response = 'Введите текст напоминания'
                    send_message.bot_response = bot_response
                    importlib.reload(send_message)
                    reminders[str(chat_id)] = {
                        "mode": mode,
                        "step": 1,  # шаги: 1-текст, 2-время/дата/день
                        "text": "",
                        "time": "",
                        "date": "",
                        "day": ""
                    }
                    with open("reminders.json", "w", encoding="utf-8") as f:
                        json.dump(reminders, f, ensure_ascii=False, indent=4)
                    continue

                # Проверка, есть ли пользователь в процессе добавления напоминания
                elif str(chat_id) in reminders and reminders[str(chat_id)]["step"] != 3:
                    reminder = reminders[str(chat_id)]

                    # Шаг 1: ввод текста
                    if reminder["step"] == 1:
                        reminder["text"] = user_text
                        reminder["step"] = 2
                        reminder_prompts = {
                            "once": "Введите дату и время в формате YYYY-MM-DD HH:MM",
                            "daily": "Введите время напоминания HH:MM",
                            "weekly": "Введите день недели (например Monday) и время HH:MM через пробел"
                        }

                        bot_response = reminder_prompts[reminder["mode"]]
                        send_message.bot_response = bot_response
                        importlib.reload(send_message)

                        with open("reminders.json", "w", encoding="utf-8") as f:
                            json.dump(reminders, f, ensure_ascii=False, indent=4)
                        continue

                    elif reminder["step"] == 2:
                        if reminder["mode"] == "once":
                            parts = user_text.split(" ")
                            reminder["date"] = parts[0]
                            reminder["time"] = parts[1]
                        elif reminder["mode"] == "daily":
                            reminder["time"] = user_text
                        elif reminder["mode"] == "weekly":
                            parts = user_text.split(" ")
                            reminder["day"] = parts[0]
                            reminder["time"] = parts[1]

                        reminder["step"] = 3  # завершено
                        bot_response = '✅ Напоминание добавлено!'
                        send_message.bot_response = bot_response
                        importlib.reload(send_message)
                        with open("reminders.json", "w", encoding="utf-8") as f:
                            json.dump(reminders, f, ensure_ascii=False, indent=4)
                        continue

                else:
                    ai.user_text = user_text
                    importlib.reload(ai)
                    bot_response = ai.response_text
                    with open("bot.log", "a", encoding="utf-8") as f:
                        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Ответ бота: {bot_response}\n")
                    send_message.bot_response = bot_response
                    importlib.reload(send_message)

            elif "message" in update and "voice" in update["message"]:
                voice.voice_file_id = update["message"]["voice"]["file_id"]
                voice.chat_id = chat_id

                importlib.reload(voice)
                recognized_text = voice.recognized_text
                with open("bot.log", "a", encoding="utf-8") as f:
                    f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Пользователь (ГС): {recognized_text}\n")

                # Передаем распознанный текст в ai.py
                if recognized_text:
                    ai.user_text = recognized_text
                    importlib.reload(ai)
                    bot_response = ai.response_text
                    with open("bot.log", "a", encoding="utf-8") as f:
                        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Ответ бота: {bot_response}\n")
                    send_message.bot_response = bot_response
                    importlib.reload(send_message)

            importlib.reload(scheduler)
            time.sleep(1)
    except Exception as e:
        with open("bot.log", "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Ошибка: {e}\n")


