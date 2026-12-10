
import os
import requests
from flask import Flask, request

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
VIP_PASS = os.getenv("VIP_PASS", "").strip()

app = Flask(__name__)

if not BOT_TOKEN:
    print("ERROR: BOT_TOKEN missing in Render Environment")

BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

KEYBOARD = {
    "keyboard": [
        [{"text": "📊 GET SIGNAL"}, {"text": "⚡ GET OTC SIGNAL"}],
        [{"text": "👑 VIP STATUS"}, {"text": "❓ HELP"}]
    ],
    "resize_keyboard": True
}

vip_users = set()

def send_message(chat_id, message):
    if not BOT_TOKEN:
        print("BOT_TOKEN missing")
        return

    try:
        r = requests.post(
            BASE_URL + "/sendMessage",
            json={
                "chat_id": chat_id,
                "text": message,
                "reply_markup": KEYBOARD
            },
            timeout=15
        )
        print("Telegram response:", r.text)
    except Exception as e:
        print("Telegram error:", e)

@app.route("/")
def home():
    return "BRAJESH AI BOT RUNNING"

@app.route("/health")
def health():
    return {"status": "running"}

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}
    message = data.get("message", {})

    if not message:
        return "OK", 200

    chat_id = message.get("chat", {}).get("id")
    text = message.get("text", "").strip()

    if not chat_id:
        return "OK", 200

    if text == "/start":
        if chat_id in vip_users:
            send_message(chat_id, "👑 BRAJESH AI is Ready!\nSignal button dabayein.")
        else:
            send_message(chat_id, "Welcome to BRAJESH AI!\nVIP password bhejein.")
        return "OK", 200

    if chat_id not in vip_users:
        if VIP_PASS and text == VIP_PASS:
            vip_users.add(chat_id)
            send_message(chat_id, "✅ VIP Access Granted!")
        else:
            send_message(chat_id, "🔒 VIP Locked. Apna VIP password bhejein.")
        return "OK", 200

    if text == "📊 GET SIGNAL":
        send_message(chat_id, "📊 Market Analyzer abhi connect nahi hai. Live data connection zaroori hai.")
    elif text == "⚡ GET OTC SIGNAL":
        send_message(chat_id, "⚡ Pocket Option OTC data abhi connect nahi hai. Fake signal nahi diya jayega.")
    elif text == "👑 VIP STATUS":
        send_message(chat_id, "✅ Your VIP Access is Active.")
    elif text == "❓ HELP":
        send_message(chat_id, "Buttons dabakar Bot use karein.")

    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
