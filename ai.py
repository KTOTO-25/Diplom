from mistralai import Mistral
from dotenv import load_dotenv
import os
import time


load_dotenv()
MISTRAL_API_KEY = os.getenv('MISTRAL_API_KEY')

client = Mistral(api_key=MISTRAL_API_KEY)

try:
    user_text
except NameError:
    user_text = ''

if user_text == '':
    response_text = ''
else:
    try:
        with open("bot.log", "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | AI запрос: {user_text}\n")
        response = client.chat.complete(
            model = 'mistral-large-latest',
            messages = [
                {'role' : 'system', 'content' : 'Ты дружелюбный Telegram-бот.'},
                {'role': 'user', 'content': user_text}
            ]
        )
        response_text = response.choices[0].message.content
        with open("bot.log", "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | AI ответ: {response_text}\n")

    except Exception as err:
        with open("bot.log", "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Ошибка Mistral: {err}\n")
        print('Ошибка Mistral', err)
        response_text = "Ошибка при обращении к ИИ."



