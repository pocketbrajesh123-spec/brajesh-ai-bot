import time
import threading
import random
import os
from datetime import datetime, timedelta, timezone
from flask import Flask
import requests
import yfinance as yf
import pandas as pd

BOT_TOKEN = "8660155193:AAF8dGT_6kbg5mUFDuYt2vzwAYb2FTqD3YY"
CHAT_ID = "8908604348"

REAL_PAIRS = [
    ("EURUSD", "EURUSD=X"), ("GBPUSD", "GBPUSD=X"), ("USDJPY", "USDJPY=X"),
    ("AUDUSD", "AUDUSD=X"), ("USDCAD", "USDCAD=X"), ("USDCHF", "USDCHF=X"),
    ("NZDUSD", "NZDUSD=X"), ("EURGBP", "EURGBP=X"), ("EURJPY", "EURJPY=X"),
    ("GBPJPY", "GBPJPY=X"), ("AUDJPY", "AUDJPY=X"), ("XAUUSD", "GC=F")
]

OTC_PAIRS = [
    ("EURUSD-OTC", "EURUSD=X"), ("GBPUSD-OTC", "GBPUSD=X"), ("USDJPY-OTC", "USDJPY=X"),
    ("AUDUSD-OTC", "AUDUSD=X"), ("USDCAD-OTC", "USDCAD=X"), ("USDCHF-OTC", "USDCHF=X"),
    ("NZDUSD-OTC", "NZDUSD=X"), ("EURGBP-OTC", "EURGBP=X"), ("EURJPY-OTC", "EURJPY=X"),
    ("EURCAD-OTC", "EURCAD=X"), ("EURAUD-OTC", "EURAUD=X"), ("EURNZD-OTC", "EURNZD=X"),
    ("GBPJPY-OTC", "GBPJPY=X"), ("GBPCAD-OTC", "GBPCAD=X"), ("GBPAUD-OTC", "GBPAUD=X"),
    ("AUDJPY-OTC", "AUDJPY=X"), ("AUDCAD-OTC", "AUDCAD=X"), ("CADCHF-OTC", "CADCHF=X"),
    ("XAUUSD-OTC", "GC=F"), ("BTCUSD-OTC", "BTC-USD"), ("ETHUSD-OTC", "ETH-USD"),
    ("#AAPL-OTC", "AAPL"), ("#TSLA-OTC", "TSLA"), ("#NVDA-OTC", "NVDA")
]

IST = timezone(timedelta(hours=5, minutes=30))
BASE_URL = chr(104)+chr(116)+chr(116)+chr(112)+chr(115)+chr(58)+chr(47)+chr(47)+chr(97)+chr(112)+chr(105)+chr(46)+chr(116)+chr(101)+chr(108)+chr(101)+chr(103)+chr(114)+chr(97)+chr(109)+chr(46)+chr(111)+chr(114)+chr(103)+chr(47)+chr(98)+chr(111)+chr(116) + BOT_TOKEN

KEYBOARD = {
    "keyboard": [[{"text": "📊 GET SIGNAL"}, {"text": "⚡ GET OTC SIGNAL"}]],
    "resize_keyboard": True
}

app = Flask(__name__)

@app.route("/")
def home():
    return "BRAJESH AI 24/7 IS RUNNING!"

def send_tg(msg, reply_to=None):
    payload = {"chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML", "reply_markup": KEYBOARD}
    if reply_to:
        payload["reply_to_message_id"] = reply_to
    try:
        res = requests.post(BASE_URL + "/sendMessage", json=payload, timeout=10).json()
        return res.get("result", {}).get("message_id")
    except Exception as e:
        print("TG Error:", e)
        return None

def format_msg(pair_name, entry_time, direction, setup_name):
    d_txt = "🔼 UP" if direction == "UP" else "🔽 DOWN"
    tr_txt = "Buy" if direction == "UP" else "Sell"
    return (
        f"👑 <b>BRAJESH AI 24/7</b> 👑\n\n"
        f"🅿️ <b>POCKET OPTION SIGNAL</b> 🔵\n\n"
        f"📌 <b>Pair:</b> {pair_name}\n"
        f"⌛ <b>Timeframe:</b> 1 Minute\n"
        f"🕒 <b>Entry Time:</b> {entry_time}\n"
        f"📍 <b>Direction:</b> {d_txt}\n"
        f"🚦 <b>Trend:</b> {tr_txt} ({setup_name})\n"
        f"────────────────────\n"
        f"🇮🇳 <i>All times are in UTC+5:30 (India Standard Time)</i>\n"
        f"💲 <i>Follow Proper Money Management</i>\n"
        f"⏳ <i>Always Select 1 Minute time frame</i>"
    )

def check_result_bg(ticker, direction, entry_price, msg_id):
    try:
        time.sleep(62)
        df = yf.download(ticker, period="1d", interval="1m", progress=False)
        if df.empty:
            return
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        close_price = float(df["Close"].iloc[-2])

        win = (direction == "UP" and close_price > entry_price) or (direction == "DOWN" and close_price < entry_price)
        if win:
            send_tg("✅ <b>WIN</b>", reply_to=msg_id)
        else:
            time.sleep(60)
            df2 = yf.download(ticker, period="1d", interval="1m", progress=False)
            if not df2.empty:
                if isinstance(df2.columns, pd.MultiIndex):
                    df2.columns = df2.columns.get_level_values(0)
                close_price2 = float(df2["Close"].iloc[-2])
                mtg = (direction == "UP" and close_price2 > close_price) or (direction == "DOWN" and close_price2 < close_price)
                send_tg("✅¹ <b>MTG WIN</b>" if mtg else "❌ <b>LOSS</b>", reply_to=msg_id)
    except Exception as e:
        print("Result check err:", e)

def evaluate_df(df):
    if df is None or df.empty or len(df) < 20:
        return None
    df = df.dropna()
    if len(df) < 20:
        return None

    close_s = df["Close"].astype(float)
    ema20 = float(close_s.ewm(span=20, adjust=False).mean().iloc[-2])
    delta = close_s.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, 1e-9)
    rsi = float((100 - (100 / (1 + rs))).iloc[-2])

    c1 = df.iloc[-3]
    c2 = df.iloc[-2]
    o1, cl1 = float(c1["Open"]), float(c1["Close"])
    o2, h2, l2, cl2 = float(c2["Open"]), float(c2["High"]), float(c2["Low"]), float(c2["Close"])

    recent = df.iloc[-15:-2]
    support = float(recent["Low"].min())
    resistance = float(recent["High"].max())

    body2 = abs(cl2 - o2)
    upper_wick = h2 - max(o2, cl2)
    lower_wick = min(o2, cl2) - l2
    rng = h2 - l2 if (h2 - l2) > 0 else 0.00001

    # Priority 1: Strong Price Action Patterns (Score 100)
    if cl1 < o1 and cl2 > o2 and cl2 > o1 and o2 <= cl1 and cl2 > ema20:
        return (100, "UP", "Bullish Engulfing", cl2)
    if cl1 > o1 and cl2 < o2 and cl2 < o1 and o2 >= cl1 and cl2 < ema20:
        return (100, "DOWN", "Bearish Engulfing", cl2)
    if lower_wick > (body2 * 2) and (lower_wick / rng) > 0.55 and l2 <= support * 1.001:
        return (95, "UP", "Support Rejection Pin Bar", cl2)
    if upper_wick > (body2 * 2) and (upper_wick / rng) > 0.55 and h2 >= resistance * 0.999:
        return (95, "DOWN", "Resistance Rejection Pin Bar", cl2)
    if cl2 > resistance and (body2 / rng) > 0.6:
        return (90, "UP", "Resistance Breakout", cl2)
    if cl2 < support and (body2 / rng) > 0.6:
        return (90, "DOWN", "Support Breakout", cl2)

    # Priority 2: Best Price Action Momentum + EMA20 Trend
    score = abs(rsi - 50)
    if cl2 > ema20 and rsi < 70:
        return (score, "UP", "EMA20 Bullish Momentum", cl2)
    elif cl2 < ema20 and rsi > 30:
        return (score, "DOWN", "EMA20 Bearish Momentum", cl2)
    else:
        d = "DOWN" if rsi >= 50 else "UP"
        return (score, d, "RSI Reversal Zone", cl2)

def fast_scan(pair_list, label):
    send_tg(f"⚡ <b>Scanning {label}...</b>")
    sample = random.sample(pair_list, min(6, len(pair_list)))
    tickers = list(set([t for _, t in sample]))

    try:
        raw = yf.download(tickers, period="1d", interval="1m", group_by="ticker", progress=False, threads=True)
    except Exception as e:
        send_tg("⚠️ Market server busy hai, 5 second baad dubara click karein.")
        return

    best = None
    for display_name, ticker in sample:
        try:
            sub = raw[ticker] if len(tickers) > 1 else raw
            res = evaluate_df(sub)
            if res:
                score, direction, setup, price = res
                if not best or score > best[0]:
                    best = (score, display_name, ticker, direction, setup, price)
        except Exception:
            continue

    if best:
        _, display_name, ticker, direction, setup, price = best
        et = (datetime.now(IST) + timedelta(minutes=1)).replace(second=0).strftime("%H:%M:%S")
        msg = format_msg(display_name, et, direction, setup)
        msg_id = send_tg(msg)
        if msg_id:
            threading.Thread(target=check_result_bg, args=(ticker, direction, price, msg_id), daemon=True).start()
    else:
        send_tg("⚠️ Market data abhi update ho raha hai, 10 second baad dubara dabayein.")

def bot_worker():
    last_id = 0
    try:
        init_res = requests.get(f"{BASE_URL}/getUpdates?offset=-1", timeout=10).json()
        if init_res.get("result"):
            last_id = init_res["result"][-1]["update_id"]
    except Exception:
        pass

    send_tg("👑 <b>BRAJESH AI 24/7 (Super-Fast Engine Live!)</b>\n\nAb dono buttons par <b>2 second</b> mein signal milega 👇")

    while True:
        try:
            res = requests.get(f"{BASE_URL}/getUpdates?offset={last_id+1}&timeout=10", timeout=15).json()
            for u in res.get("result", []):
                last_id = u["update_id"]
                txt = u.get("message", {}).get("text", "")
                if "GET OTC SIGNAL" in txt.upper():
                    threading.Thread(target=fast_scan, args=(OTC_PAIRS, "Live OTC Pairs"), daemon=True).start()
                elif "GET SIGNAL" in txt.upper() or "/SIGNAL" in txt.upper():
                    threading.Thread(target=fast_scan, args=(REAL_PAIRS, "Real Market Pairs"), daemon=True).start()
        except Exception as e:
            print("Err:", e)
        time.sleep(1)

threading.Thread(target=bot_worker, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
