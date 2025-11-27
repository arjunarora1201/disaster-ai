import os
import requests

BOT = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_IDS = os.getenv("TELEGRAM_CHAT_IDS", "").split(",")

def send_telegram(text: str):
    if not (BOT and CHAT_IDS):
        print("[telegram] not configured:", text)
        return

    url = f"https://api.telegram.org/bot{BOT}/sendMessage"
    for chat in CHAT_IDS:
        if not chat.strip():
            continue
        try:
            requests.post(
                url,
                data={"chat_id": chat.strip(), "text": text, "parse_mode": "HTML"},
                timeout=10,
            )
        except Exception as e:
            print(f"[telegram] failed to send to {chat}: {e}")