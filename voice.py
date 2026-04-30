import whisper
from dotenv import load_dotenv
import os
import requests

load_dotenv()
TOKEN = os.getenv("TOKEN")

# Загружаем модель Whisper один раз
model = whisper.load_model("small")  # можно tiny для ускорения

# Переменные для main.py
try:
    voice_file_id
except NameError:
    voice_file_id = None

try:
    chat_id
except NameError:
    chat_id = None

try:
    if voice_file_id and chat_id:
        # Скачиваем файл с Telegram
        file_info = requests.get(f"https://api.telegram.org/bot{TOKEN}/getFile?file_id={voice_file_id}").json()
        file_path = file_info['result']['file_path']
        voice_url = f"https://api.telegram.org/file/bot{TOKEN}/{file_path}"

        voice_data = requests.get(voice_url).content
        with open("voice.ogg", "wb") as f:
            f.write(voice_data)

        # Распознаем текст
        result = model.transcribe("voice.ogg", fp16=False)
        recognized_text = result['text']
        print("Распознанный текст:", recognized_text)
    else:
        recognized_text = ""

except Exception as e:
    with open("bot.log", "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Ошибка распознавания | {chat_id} | {e}\n")