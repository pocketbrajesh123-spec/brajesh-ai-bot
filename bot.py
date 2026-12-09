import time
import threading
import random
import os
from datetime import datetime, timedelta, timezone
from flask import Flask, request
import requests
import yfinance as yf
import pandas as pd

BOT_TOKEN = "8660155193:AAF8dGT_6kbg5mUFDuYt2vzwAYb2FTqD3YY"
DEFAULT_CHAT_ID = "8908604348"
RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL", "")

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

def send_tg(msg, chat_id=DEFAULT_CHAT_ID, reply_to=None):
    payload = {"chat_id": chat_id, "text": msg, "parse_mode": "HTML", "reply_markup": KEYBOARD}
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

def check_exact_candle(ticker, target_dt_utc):
    df = yf.download(ticker, period="1d", interval="1m", progress=False)
    if df is None or df.empty:
        return None
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df.index = pd.to_datetime(df.index, utc=True)
    target_min = target_dt_utc.replace(second=0, microsecond=0)

    if target_min in df.index:
        row = df.loc[target_min]
        return float(row["Open"]), float(row["Close"])
    return None

def check_result_bg(ticker, direction, entry_dt_ist, msg_id, chat_id):
    try:
        expiry_ist = entry_dt_ist + timedelta(seconds=66)
        wait_sec = (expiry_ist - datetime.now(IST)).total_seconds()
        if wait_sec > 0:
            time.sleep(wait_sec)

        entry_utc = entry_dt_ist.astimezone(timezone.utc)
        res = check_exact_candle(ticker, entry_utc)

        if res:
            open_p, close_p = res
            win = (direction == "UP" and close_p > open_p) or (direction == "DOWN" and close_p < open_p)
            if win:
                send_tg(f"✅ <b>WIN</b> <i>({open_p:.5f} ➔ {close_p:.5f})</i>", chat_id=chat_id, reply_to=msg_id)
                return

        mtg_entry_ist = entry_dt_ist + timedelta(minutes=1)
        mtg_expiry_ist = mtg_entry_ist + timedelta(seconds=66)
        wait_mtg = (mtg_expiry_ist - datetime.now(IST)).total_seconds()
        if wait_mtg > 0:
            time.sleep(wait_mtg)

        mtg_utc = mtg_entry_ist.astimezone(timezone.utc)
        res2 = check_exact_candle(ticker, mtg_utc)
        if res2:
            open_p2, close_p2 = res2
            mtg_win = (direction == "UP" and close_p2 > open_p2) or (direction == "DOWN" and close_p2 < open_p2)
            if mtg_win:
                send_tg(f"✅¹ <b>MTG WIN</b> <i>({open_p2:.5f} ➔ {close_p2:.5f})</i>", chat_id=chat_id, reply_to=msg_id)
            else:
                send_tg(f"❌ <b>LOSS</b> <i>({open_p2:.5f} ➔ {close_p2:.5f})</i>", chat_id=chat_id, reply_to=msg_id)
    except Exception as e:
        print("Result check err:", e)

def evaluate_all_price_action(df):
    if df is None or df.empty or len(df) < 55:
        return None
    df = df.dropna()
    if len(df) < 55:
        return None

    close_s = df["Close"].astype(float)
    ema20 = close_s.ewm(span=20, adjust=False).mean()
    ema50 = close_s.ewm(span=50, adjust=False).mean()

    c0 = df.iloc[-4]
    c1 = df.iloc[-3]
    c2 = df.iloc[-2]

    o0, h0, l0, cl0 = float(c0["Open"]), float(c0["High"]), float(c0["Low"]), float(c0["Close"])
    o1, h1, l1, cl1 = float(c1["Open"]), float(c1["High"]), float(c1["Low"]), float(c1["Close"])
    o2, h2, l2, cl2 = float(c2["Open"]), float(c2["High"]), float(c2["Low"]), float(c2["Close"])

    e20 = float(ema20.iloc[-2])
    e50 = float(ema50.iloc[-2])

    recent = df.iloc[-18:-2]
    support = float(recent["Low"].min())
    resistance = float(recent["High"].max())

    body0 = abs(cl0 - o0)
    body1 = abs(cl1 - o1)
    body2 = abs(cl2 - o2)
    upper_wick = h2 - max(o2, cl2)
    lower_wick = min(o2, cl2) - l2
    rng = h2 - l2 if (h2 - l2) > 0 else 0.00001

    uptrend = (cl2 > e20) and (e20 > e50)
    downtrend = (cl2 < e20) and (e20 < e50)

    if uptrend and cl1 < o1 and cl2 > o2 and body2 > body1 * 1.15 and cl2 > o1 and o2 <= cl1:
        return (100, "UP", "Bullish Engulfing + Trend")
    if downtrend and cl1 > o1 and cl2 < o2 and body2 > body1 * 1.15 and cl2 < o1 and o2 >= cl1:
        return (100, "DOWN", "Bearish Engulfing + Trend")
    if cl0 < o0 and body0 > body1 * 1.5 and cl2 > o2 and cl2 > (o0 + cl0) / 2 and l1 <= support * 1.001:
        return (98, "UP", "Morning Star Reversal")
    if cl0 > o0 and body0 > body1 * 1.5 and cl2 < o2 and cl2 < (o0 + cl0) / 2 and h1 >= resistance * 0.999:
        return (98, "DOWN", "Evening Star Reversal")
    if uptrend and lower_wick > (body2 * 2.3) and (lower_wick / rng) > 0.65 and l2 <= support * 1.0008:
        return (95, "UP", "Support Rejection Pin Bar")
    if downtrend and upper_wick > (body2 * 2.3) and (upper_wick / rng) > 0.65 and h2 >= resistance * 0.9992:
        return (95, "DOWN", "Resistance Rejection Pin Bar")
    if uptrend and cl2 > resistance and cl1 <= resistance and (body2 / rng) > 0.72:
        return (90, "UP", "Clean Resistance Breakout")
    if downtrend and cl2 < support and cl1 >= support and (body2 / rng) > 0.72:
        return (90, "DOWN", "Clean Support Breakout")

    return None

def fast_scan(pair_list, label, chat_id):
    send_tg(f"🔍 <b>Scanning {label} (All Price Action Pro)...</b>", chat_id=chat_id)
    sample = pair_list.copy()
    random.shuffle(sample)
    tickers = list(set([t for _, t in sample]))

    try:
        raw = yf.download(tickers, period="1d", interval="1m", group_by="ticker", progress=False, threads=True)
    except Exception:
        send_tg("⚠️ Market server busy hai, 5 second baad dubara click karein.", chat_id=chat_id)
        return

    best = None
    for display_name, ticker in sample:
        try:
            sub = raw[ticker] if len(tickers) > 1 else raw
            res = evaluate_all_price_action(sub)
            if res:
                score, direction, setup = res
                if not best or score > best[0]:
                    best = (score, display_name, ticker, direction, setup)
        except Exception:
            continue

    if best:
        _, display_name, ticker, direction, setup = best
        now_ist = datetime.now(IST)
        add_min = 2 if now_ist.second >= 50 else 1
        entry_dt_ist = (now_ist + timedelta(minutes=add_min)).replace(second=0, microsecond=0)
        et_str = entry_dt_ist.strftime("%H:%M:%S")

        msg = format_msg(display_name, et_str, direction, setup)
        msg_id = send_tg(msg, chat_id=chat_id)
        if msg_id:
            threading.Thread(target=check_result_bg, args=(ticker, direction, entry_dt_ist, msg_id, chat_id), daemon=True).start()
    else:
        send_tg("⚠️ <b>Abhi koi A+ Price Action setup nahi bana hai.</b>\n1 minute baad dubara check karein!", chat_id=chat_id)

@app.route("/")
def home():
    if RENDER_URL:
        try:
            requests.get(f"{BASE_URL}/setWebhook?url={RENDER_URL}/webhook", timeout=5)
        except Exception:
            pass
    return f"BRAJESH AI 24/7 MULTI-USER WEBHOOK LIVE ({RENDER_URL})"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}
    message = data.get("message", {})
    txt = message.get("text", "")
    user_chat_id = message.get("chat", {}).get("id", DEFAULT_CHAT_ID)

    if "GET OTC SIGNAL" in txt.upper():
        threading.Thread(target=fast_scan, args=(OTC_PAIRS, "Live OTC Pairs", user_chat_id), daemon=True).start()
    elif "GET SIGNAL" in txt.upper() or "/SIGNAL" in txt.upper():
        threading.Thread(target=fast_scan, args=(REAL_PAIRS, "Real Market Pairs", user_chat_id), daemon=True).start()
    elif "/START" in txt.upper():
@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}
    message = data.get("message", {})
    txt = message.get("text", "")
    user_chat_id = message.get("chat", {}).get("id", DEFAULT_CHAT_ID)

    if "GET OTC SIGNAL" in txt.upper():
        threading.Thread(target=fast_scan, args=(OTC_PAIRS, "Live OTC Pairs", user_chat_id), daemon=True).start()
    elif "GET SIGNAL" in txt.upper() or "/SIGNAL" in txt.upper():
        threading.Thread(target=fast_scan, args=(REAL_PAIRS, "Real Market Pairs", user_chat_id), daemon=True).start()
    elif "/START" in txt.upper():
        send_tg("👑 <b>BRAJESH AI 24/7 Ready!</b>\nNeeche button dabakar turant Price Action signal lein 👇", chat_id=user_chat_id)
    return "OK", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
