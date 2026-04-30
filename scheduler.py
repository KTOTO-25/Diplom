import json
import datetime
import requests
import os
from dotenv import load_dotenv
import time

load_dotenv()
TOKEN = os.getenv("TOKEN")
URL = f"https://api.telegram.org/bot{TOKEN}"


if os.path.exists("reminders.json"):
    with open("reminders.json", "r", encoding="utf-8") as f:
        reminders = json.load(f)
else:
    reminders = {}

now = datetime.datetime.now()
current_time = now.strftime("%H:%M")
current_date = now.strftime("%Y-%m-%d")
current_day = now.strftime("%A")

updated = False

for user_chat_id in list(reminders.keys()):
    reminder = reminders[user_chat_id]

    if reminder.get("step") != 3:
        continue

    send = False
    if reminder["mode"] == "once" and reminder.get("date") == current_date and reminder.get("time") == current_time:
        send = True
    elif reminder["mode"] == "daily" and reminder.get("time") == current_time:
        send = True
    elif reminder["mode"] == "weekly" and reminder.get("day") == current_day and reminder.get("time") == current_time:
        send = True

    if send:
        try:
            requests.post(URL + "/sendMessage", json={
                "chat_id": user_chat_id,
                "text": f"⏰ Напоминание: {reminder['text']}"
            }, timeout=10)
            with open("bot.log", "a", encoding="utf-8") as f:
                f.write(
                    f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Напоминание отправлено | {user_chat_id} | {reminder['text']}\n")
        except Exception as e:
            with open("bot.log", "a", encoding="utf-8") as f:
                f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Ошибка напоминания | {user_chat_id} | {e}\n")

        if reminder["mode"] == "once":
            del reminders[user_chat_id]
            with open("bot.log", "a", encoding="utf-8") as f:
                f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Ошибка напоминания | {user_chat_id} | {e}\n")

        updated = True

# Сохраняем изменения
if updated:
    with open("reminders.json", "w", encoding="utf-8") as f:
        json.dump(reminders, f, ensure_ascii=False, indent=4)

time.sleep(60)  # проверка каждую минуту