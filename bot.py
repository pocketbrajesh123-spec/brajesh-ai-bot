
import os
import logging
import requests
from flask import Flask, request, jsonify
from threading import Lock

app = Flask(__name__)

# ================= CONFIG =================

BOT_TOKEN = os.getenv("8660155193:AAF8dGT_6kbg5mUFDuYt2vzwAYb2FTqD3YY", "")
VIP_PASS = os.getenv("BRAJESH@2027", "")
ADMIN_ID = os.getenv("8908604348", "")

TELEGRAM = f"https://api.telegram.org/bot{BOT_TOKEN}"

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("BRAJESH_AI")

vip_users = set()
lock = Lock()

# ================= TELEGRAM =================

def telegram(method, payload):
    if not BOT_TOKEN:
        log.error("BOT_TOKEN missing")
        return None

    try:
        response = requests.post(
            f"{TELEGRAM}/{method}",
            json=payload,
            timeout=20
        )
        return response.json()
    except Exception as e:
        log.error("Telegram error: %s", e)
        return None


def send(chat_id, message, keyboard=None):
    data = {
        "chat_id": chat_id,
        "text": message
    }

    if keyboard:
        data["reply_markup"] = keyboard

    return telegram("sendMessage", data)


def main_keyboard():
    return {
        "inline_keyboard": [
            [
                {"text": "📊 GET SIGNAL", "callback_data": "signal"},
                {"text": "⚡ GET OTC SIGNAL", "callback_data": "otc"}
            ],
            [
                {"text": "👑 VIP STATUS", "callback_data": "vip"},
                {"text": "ℹ️ HELP", "callback_data": "help"}
            ]
        ]
    }


def is_admin(chat_id):
    return ADMIN_ID and str(chat_id) == str(ADMIN_ID)


def has_access(chat_id):
    with lock:
        return is_admin(chat_id) or str(chat_id) in vip_users


# ================= START =================

def start_bot(chat_id):
    message = (
        "👑 BRAJESH AI 1.0\n\n"
        "Welcome to BRAJESH AI!\n\n"
        "🔐 VIP access ke liye apna VIP password bhejein.\n"
        "Access milne ke baad buttons use kar sakte hain."
    )
    send(chat_id, message, main_keyboard())


# ================= VIP =================

def check_vip(chat_id, password):
    if not VIP_PASS:
        send(chat_id, "⚠️ VIP system configure nahi hai.")
        return

    if password == VIP_PASS:
        with lock:
            vip_users.add(str(chat_id))

        send(
            chat_id,
            "✅ VIP ACCESS ACTIVATED!\n\n"
            "BRAJESH AI mein aapka swagat hai.",
            main_keyboard()
        )
    else:
        send(chat_id, "❌ Wrong VIP password. Dobara try karein.")


# ================= SIGNAL =================

def send_signal_info(chat_id, otc=False):
    if not has_access(chat_id):
        send(chat_id, "🔒 VIP access required. Pehle VIP password bhejein.")
        return

    market = "POCKET OPTION OTC" if otc else "MARKET"

    send(
        chat_id,
        f"📊 BRAJESH AI 1.0\n\n"
        f"Market: {market}\n\n"
        "⚠️ Live market data connection abhi configure nahi hai.\n"
        "Isliye abhi UP/DOWN signal generate nahi kiya gaya.\n\n"
        "Real data connect hone ke baad analysis available hoga.",
        main_keyboard()
    )


# ================= CALLBACKS =================

def handle_callback(callback):
    callback_id = callback.get("id")
    data = callback.get("data", "")
    message = callback.get("message", {})
    chat_id = str(message.get("chat", {}).get("id", ""))

    if callback_id:
        telegram("answerCallbackQuery", {
            "callback_query_id": callback_id
        })

    if not chat_id:
        return

    if data == "signal":
        send_signal_info(chat_id, otc=False)

    elif data == "otc":
        send_signal_info(chat_id, otc=True)

    elif data == "vip":
        status = "ACTIVE ✅" if has_access(chat_id) else "NOT ACTIVE ❌"
        send(chat_id, f"👑 VIP STATUS: {status}")

    elif data == "help":
        send(
            chat_id,
            "ℹ️ BRAJESH AI HELP\n\n"
            "/start - Start bot\n"
            "/help - Help\n"
            "/vip - VIP status\n\n"
            "VIP password bhejkar access activate karein."
        )


# ================= WEBHOOK =================

@app.route("/", methods=["GET"])
def home():
    return "BRAJESH AI 1.0 is running!"


@app.route("/webhook", methods=["POST"])
def webhook():
    update = request.get_json(silent=True) or {}

    try:
        if "callback_query" in update:
            handle_callback(update["callback_query"])
            return jsonify(ok=True)

        msg = update.get("message", {})
        chat = msg.get("chat", {})
        chat_id = str(chat.get("id", ""))
        text = (msg.get("text") or "").strip()

        if not chat_id or not text:
            return jsonify(ok=True)

        if text == "/start":
            start_bot(chat_id)

        elif text == "/help":
            send(
                chat_id,
                "Commands:\n/start - Start\n/help - Help\n/vip - VIP status"
            )

        elif text == "/vip":
            status = "ACTIVE ✅" if has_access(chat_id) else "NOT ACTIVE ❌"
            send(chat_id, f"👑 VIP STATUS: {status}")

        elif text.startswith("/"):
            send(chat_id, "Unknown command. /help bhejein.")

        elif has_access(chat_id):
            send(
                chat_id,
                "✅ Aapka access active hai.\n"
                "Neeche buttons se service select karein.",
                main_keyboard()
            )

        else:
            check_vip(chat_id, text)

    except Exception:
        log.exception("Webhook processing error")

    return jsonify(ok=True)


# ================= HEALTH CHECK =================

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "running",
        "bot": "BRAJESH AI 1.0"
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "10000"))
    )
