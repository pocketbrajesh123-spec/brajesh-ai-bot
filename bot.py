
import os
import requests
from flask import Flask, request

app = Flask(__name__)

BOT_TOKEN = os.getenv("8660155193:AAF8dGT_6kbg5mUFDuYt2vzwAYb2FTqD3YY", "")
VIP_PASS = os.getenv("BRAJESH@VIP2027", "")
CHAT_ID = os.getenv("8908604348", "")

TELEGRAM = f"https://api.telegram.org/bot{BOT_TOKEN}"

vip_users = set()

def send(chat_id, message):
    if not BOT_TOKEN:
        return
    requests.post(
        f"{TELEGRAM}/sendMessage",
        json={"chat_id": chat_id, "text": message},
        timeout=15
    )

@app.route("/", methods=["GET"])
def home():
    return "BRAJESH AI 1.0 is running!"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}
    msg = data.get("message", {})
    chat = msg.get("chat", {})
    chat_id = str(chat.get("id", ""))
    text = msg.get("text", "").strip()

    if not chat_id or not text:
        return {"ok": True}

    if text == "/start":
        send(chat_id,
             "🤖 BRAJESH AI 1.0\n\n"
             "Welcome!\n"
             "VIP access ke liye apna password bhejein.")
    elif text == "/help":
        send(chat_id,
             "Commands:\n/start - Start bot\n/help - Help\n"
             "VIP password se access milega.")
    elif text == VIP_PASS and VIP_PASS:
        vip_users.add(chat_id)
        send(chat_id, "✅ VIP Access Activated!")
    elif chat_id in vip_users:
        send(chat_id,
             "📊 BRAJESH AI 1.0\n"
             "Market data analyzer setup pending.\n"
             "Abhi verified live signal available nahi hai.")
    else:
        send(chat_id, "❌ Wrong VIP password. Try again.")

    return {"ok": True}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 10000)))
