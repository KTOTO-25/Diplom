import requests
from gtts import gTTS
import re
import time

try:
    bot_response
    chat_id
    settings
    URL
except NameError:
    bot_response = ''
    chat_id = 0
    settings = {}
    URL = ''

try:
    if settings.get(str(chat_id), "text") == "text":
        MAX_LEN = 4096
        for i in range(0, len(bot_response), MAX_LEN):
            part = bot_response[i:i + MAX_LEN]
            requests.post(URL + '/sendMessage', json={
                "chat_id": chat_id,
                "text": part
            })
            with open("bot.log", "a", encoding="utf-8") as f:
                f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Сообщение отправлено | {chat_id}\n")
    else:
        text = re.sub(r'[*_`#]', '', bot_response)
        text = re.sub(r'[^\w\s.,!?-]', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        tts = gTTS(text=text, lang="ru")
        tts.save("response.ogg")
        with open("response.ogg", "rb") as voice_file:
            files = {"voice": voice_file}
            requests.post(URL + f"/sendVoice?chat_id={chat_id}", files=files)
            with open("bot.log", "a", encoding="utf-8") as f:
                f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Голос отправлен | {chat_id}\n")

except Exception as e:
    with open("bot.log", "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Ошибка отправки | {chat_id} | {e}\n")