import os
import requests
import yfinance as yf
import pandas as pd
import numpy as np
import pytz
from datetime import datetime, timedelta
from flask import Flask, request

BOT_TOKEN = os.getenv("8660155193:AAEB9kcynAG1JKEGYuSf2ZVAjspHmLoefGo", "").strip()
VIP_PASS = os.getenv("BRAJESH2027VIP", "").strip()
PO_SSID = os.getenv("42["auth",{"sessionToken":"72c4122f8632673ac73c5d2ffa75958c","uid":"145827161","lang":"en","currentUrl":"cabinet","isChart":1}] a ha", "").strip()

app = Flask(__name__)

if not BOT_TOKEN:
    print("ERROR: BOT_TOKEN missing in Render Environment")

BASE_URL = f"https://telegram.org{BOT_TOKEN}"
IST = pytz.timezone("Asia/Kolkata")

KEYBOARD = {
    "keyboard": [
        [{"text": "📊 GET SIGNAL"}, {"text": "⚡ GET OTC SIGNAL"}],
        [{"text": "👑 VIP STATUS"}, {"text": "❓ HELP"}]
    ],
    "resize_keyboard": True
}

vip_users = set()

LIVE_PAIRS = {
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "USD/JPY": "USDJPY=X",
    "AUD/USD": "AUDUSD=X",
    "USD/CAD": "USDCAD=X",
    "EUR/JPY": "EURJPY=X"
}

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
                "parse_mode": "HTML",
                "reply_markup": KEYBOARD
            },
            timeout=15
        )
        print("Telegram response:", r.status_code)
    except Exception as e:
        print("Telegram error:", e)

def calculate_rsi(series, period=14):
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))

def analyze_pair(pair_name, ticker):
    try:
        df = yf.download(tickers=ticker, period="1d", interval="1m", progress=False)
        if df is None or len(df) < 30:
            return None

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df = df.dropna().tail(40).copy()
        if len(df) < 30:
            return None

        df["EMA9"] = df["Close"].ewm(span=9, adjust=False).mean()
        df["EMA21"] = df["Close"].ewm(span=21, adjust=False).mean()
        df["RSI"] = calculate_rsi(df["Close"], 14)

        last = df.iloc[-1]
        prev = df.iloc[-2]
        recent = df.iloc[-20:-1]

        support = recent["Low"].min()
        resistance = recent["High"].max()
        price_range = resistance - support
        if price_range == 0:
            return None

        c_open = float(last["Open"])
        c_close = float(last["Close"])
        c_high = float(last["High"])
        c_low = float(last["Low"])

        p_open = float(prev["Open"])
        p_close = float(prev["Close"])

        body = abs(c_close - c_open)
        upper_wick = c_high - max(c_open, c_close)
        lower_wick = min(c_open, c_close) - c_low

        ema9 = float(last["EMA9"])
        ema21 = float(last["EMA21"])
        rsi = float(last["RSI"])

        score = 0
        reasons = []
        direction = None

        # --- BULLISH (BUY / CALL) SETUP ---
        is_uptrend = ema9 > ema21 and c_close > ema21
        near_support = (c_low - support) <= (price_range * 0.20)
        bullish_engulfing = (p_close < p_open) and (c_close > c_open) and (c_close >= p_open) and (c_open <= p_close)
        bullish_pinbar = (lower_wick > body * 2.0) and (upper_wick < body * 0.8) and (c_close >= c_open)

        if is_uptrend and (42 <= rsi <= 68):
            if bullish_engulfing:
                direction = "BUY (CALL) 🟢"
                score = 3
                reasons.append("Uptrend (EMA 9 > 21)")
                reasons.append("Bullish Engulfing Pattern")
                if near_support:
                    score += 1
                    reasons.append("Support Zone Rejection")
            elif bullish_pinbar and near_support:
                direction = "BUY (CALL) 🟢"
                score = 3
                reasons.append("Uptrend (EMA 9 > 21)")
                reasons.append("Bullish Pin Bar at Support")

        # --- BEARISH (SELL / PUT) SETUP ---
        is_downtrend = ema9 < ema21 and c_close < ema21
        near_resistance = (resistance - c_high) <= (price_range * 0.20)
        bearish_engulfing = (p_close > p_open) and (c_close < c_open) and (c_open >= p_close) and (c_close <= p_open)
        bearish_pinbar = (upper_wick > body * 2.0) and (lower_wick < body * 0.8) and (c_close <= c_open)

        if not direction and is_downtrend and (32 <= rsi <= 58):
            if bearish_engulfing:
                direction = "SELL (PUT) 🔴"
                score = 3
                reasons.append("Downtrend (EMA 9 < 21)")
                reasons.append("Bearish Engulfing Pattern")
                if near_resistance:
                    score += 1
                    reasons.append("Resistance Zone Rejection")
            elif bearish_pinbar and near_resistance:
                direction = "SELL (PUT) 🔴"
                score = 3
                reasons.append("Downtrend (EMA 9 < 21)")
                reasons.append("Bearish Pin Bar at Resistance")

        if direction and score >= 3:
            reasons.append(f"RSI(14): {rsi:.1f}")
            return {
                "pair": pair_name,
                "direction": direction,
                "score": score,
                "reasons": reasons,
                "price": c_close
            }

        return None
    except Exception as e:
        print(f"Error analyzing {pair_name}: {e}")
        return None

def get_best_live_signal():
    now_ist = datetime.now(IST)
    if now_ist.weekday() == 5 or (now_ist.weekday() == 6 and now_ist.hour < 21):
        return (
            "⏸️ <b>Live Forex Market Closed (Weekend)</b>\n\n"
            "Saturday aur Sunday ko Normal Forex Pairs band rehte hain.\n"
            "Monday subah Live Market open hone par dobara check karein."
        )

    best_setup = None
    for pair_name, ticker in LIVE_PAIRS.items():
        result = analyze_pair(pair_name, ticker)
        if result:
            if not best_setup or result["score"] > best_setup["score"]:
                best_setup = result

    if not best_setup:
        return (
            "🔍 <b>Market Scan Complete (No Strong Setup)</b>\n\n"
            "Abhi kisi bhi Live Pair par Trend + Price Action + S&R confirm nahi ho raha hai.\n"
            "⚠️ Overtrading se bachein aur 2-3 minute baad dobara scan karein."
        )

    next_candle = (now_ist + timedelta(minutes=1)).replace(second=0, microsecond=0)
    entry_time = next_candle.strftime("%H:%M:%S IST")
    reasons_text = "\n".join([f"• {r}" for r in best_setup["reasons"]])

    return (
        f"🎯 <b>BRAJESH AI — LIVE SIGNAL</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"💱 <b>Pair:</b> {best_setup['pair']} (Normal Market)\n"
        f"📈 <b>Direction:</b> {best_setup['direction']}\n"
        f"⏰ <b>Entry Time:</b> <code>{entry_time}</code>\n"
        f"⏳ <b>Expiry:</b> 1 Minute (M1)\n"
        f"💰 <b>Current Price:</b> <code>{best_setup['price']:.5f}</code>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🧠 <b>Price Action Analysis:</b>\n"
        f"{reasons_text}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"⚠️ <i>Risk Management: Ek trade me capital ka 1-2% hi use karein.</i>"
    )

@app.route("/")
def home():
    return "BRAJESH AI BOT RUNNING"

@app.route("/health")
def health():
    return {"status": "running", "time_ist": datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")}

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
            send_message(chat_id, "👑 <b>BRAJESH AI is Ready!</b>\nNiche diye gaye buttons se Live Market scan karein.")
        else:
            send_message(chat_id, "Welcome to <b>BRAJESH AI!</b>\nVIP password bhejein.")
        return "OK", 200

    if chat_id not in vip_users:
        if VIP_PASS and text == VIP_PASS:
            vip_users.add(chat_id)
            send_message(chat_id, "✅ <b>VIP Access Granted!</b>\nAb aap Live Signal scan kar sakte hain.")
        else:
            send_message(chat_id, "🔒 <b>VIP Locked.</b> Apna VIP password bhejein.")
        return "OK", 200

    if text == "📊 GET SIGNAL":
        send_message(chat_id, "⏳ <i>Live Market candles scan ho rahi hain (Trend + S&R + Patterns)...</i>")
        signal_msg = get_best_live_signal()
        send_message(chat_id, signal_msg)

    elif text == "⚡ GET OTC SIGNAL":
        if not PO_SSID:
            send_message(
                chat_id,
                "⚡ <b>OTC Market Feed Offline</b>\n\n"
                "Pocket Option OTC pairs ka data private hota hai. Bina Authorized Pocket Option Session ID (<code>PO_SSID</code>) ke fake/random signal nahi diya jayega.\n\n"
                "👉 Abhi <b>📊 GET SIGNAL</b> dabakar Live Forex Market analyze karein."
            )
        else:
            send_message(chat_id, "⚡ Pocket Option OTC WebSocket module agle step me activate hoga.")

    elif text == "👑 VIP STATUS":
        send_message(chat_id, "✅ <b>Your VIP Access is Active.</b>\nEngine: Price Action + S&R + EMA + RSI")

    elif text == "❓ HELP":
        send_message(
            chat_id,
            "📖 <b>BRAJESH AI Guide:</b>\n\n"
            "• <b>📊 GET SIGNAL:</b> Live Forex pairs par Trend, Support/Resistance aur Candlestick Pattern scan karta hai.\n"
            "• <b>⚡ GET OTC SIGNAL:</b> Pocket Option OTC market status check karta hai.\n"
            "• <b>👑 VIP STATUS:</b> Aapka active plan aur analyzer status dikhata hai."
        )

    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
