import time, threading, random, os
from datetime import datetime, timedelta, timezone
from flask import Flask, request
import requests, yfinance as yf, pandas as pd

BOT_TOKEN = "8660155193:AAF8dGT_6kbg5mUFDuYt2vzwAYb2FTqD3YY"
DEFAULT_CHAT_ID = "8908604348"
RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL", "")
VIP_PASS = "BRAJESH786"
unlocked = {int(DEFAULT_CHAT_ID)}

REAL_PAIRS = [
    ("EUR/USD", "EURUSD=X"), ("GBP/USD", "GBPUSD=X"), ("USD/JPY", "USDJPY=X"),
    ("AUD/USD", "AUDUSD=X"), ("USD/CAD", "USDCAD=X"), ("USD/CHF", "USDCHF=X"),
    ("NZD/USD", "NZDUSD=X"), ("EUR/GBP", "EURGBP=X"), ("EUR/JPY", "EURJPY=X"),
    ("GBP/JPY", "GBPJPY=X"), ("AUD/JPY", "AUDJPY=X")
]

OTC_PAIRS = [
    ("EUR/USD OTC", "EURUSD=X"), ("GBP/USD OTC", "GBPUSD=X"),
    ("USD/JPY OTC", "USDJPY=X"), ("AUD/USD OTC", "AUDUSD=X"),
    ("AUD/CAD OTC", "AUDCAD=X"), ("AUD/CHF OTC", "AUDCHF=X"),
    ("CHF/JPY OTC", "CHFJPY=X"), ("EUR/GBP OTC", "EURGBP=X"),
    ("USD/CAD OTC", "USDCAD=X"), ("USD/CHF OTC", "USDCHF=X"),
    ("NZD/USD OTC", "NZDUSD=X"), ("EUR/JPY OTC", "EURJPY=X"),
    ("GBP/JPY OTC", "GBPJPY=X"), ("AUD/JPY OTC", "AUDJPY=X")
]

IST = timezone(timedelta(hours=5, minutes=30))
BASE_URL = "https://telegram.org" + BOT_TOKEN
KEYBOARD = {"keyboard": [[{"text": "📊 GET SIGNAL"}, {"text": "⚡ GET OTC SIGNAL"}]], "resize_keyboard": True}
app = Flask(__name__)

def send_tg(msg, chat_id=DEFAULT_CHAT_ID, reply_to=None):
    payload = {"chat_id": chat_id, "text": msg, "parse_mode": "HTML", "reply_markup": KEYBOARD}
    if reply_to:
        payload["reply_to_message_id"] = reply_to
    try:
        return requests.post(BASE_URL + "/sendMessage", json=payload, timeout=10).json().get("result", {}).get("message_id")
    except Exception:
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

def evaluate_price_action(df):
    if df is None or df.empty or len(df) < 25:
        return None
    close_s = df["Close"].astype(float)
    ema20 = close_s.ewm(span=20, adjust=False).mean()
    ema50 = close_s.ewm(span=min(50, len(df)-1), adjust=False).mean()
    c0, c1, c2 = df.iloc[-4], df.iloc[-3], df.iloc[-2]
    o0, h0, l0, cl0 = float(c0["Open"]), float(c0["High"]), float(c0["Low"]), float(c0["Close"])
    o1, h1, l1, cl1 = float(c1["Open"]), float(c1["High"]), float(c1["Low"]), float(c1["Close"])
    o2, h2, l2, cl2 = float(c2["Open"]), float(c2["High"]), float(c2["Low"]), float(c2["Close"])
    e20, e50 = float(ema20.iloc[-2]), float(ema50.iloc[-2])
    recent = df.iloc[-16:-2]
    support, resistance = float(recent["Low"].min()), float(recent["High"].max())
    body0, body1, body2 = abs(cl0 - o0), abs(cl1 - o1), abs(cl2 - o2)
    upper_wick, lower_wick = h2 - max(o2, cl2), min(o2, cl2) - l2
    rng = h2 - l2 if (h2 - l2) > 0 else 0.00001
    uptrend, downtrend = (cl2 > e20) and (e20 >= e50), (cl2 < e20) and (e20 <= e50)

    if uptrend and cl1 < o1 and cl2 > o2 and body2 > body1 * 1.05 and cl2 > o1:
        return (100, "UP", "Bullish Engulfing + Trend")
    if downtrend and cl1 > o1 and cl2 < o2 and body2 > body1 * 1.05 and cl2 < o1:
        return (100, "DOWN", "Bearish Engulfing + Trend")
    if cl0 < o0 and body0 > body1 * 1.3 and cl2 > o2 and cl2 > (o0 + cl0) / 2 and l1 <= support * 1.0015:
        return (98, "UP", "Morning Star Reversal")
    if cl0 > o0 and body0 > body1 * 1.3 and cl2 < o2 and cl2 < (o0 + cl0) / 2 and h1 >= resistance * 0.9985:
        return (98, "DOWN", "Evening Star Reversal")
    if lower_wick > (body2 * 2.0) and (lower_wick / rng) > 0.58 and l2 <= support * 1.0015:
        return (95, "UP", "Support Rejection Pin Bar")
    if upper_wick > (body2 * 2.0) and (upper_wick / rng) > 0.58 and h2 >= resistance * 0.9985:
        return (95, "DOWN", "Resistance Rejection Pin Bar")
    if uptrend and cl2 > resistance and (body2 / rng) > 0.62:
        return (92, "UP", "Clean Resistance Breakout")
    if downtrend and cl2 < support and (body2 / rng) > 0.62:
        return (92, "DOWN", "Clean Support Breakout")
    if uptrend and cl0 > o0 and cl1 > o1 and cl2 > o2 and cl2 > cl1 > cl0 and (body2 / rng) > 0.55:
        return (88, "UP", "3-Candle Bullish Momentum")
    if downtrend and cl0 < o0 and cl1 < o1 and cl2 < o2 and cl2 < cl1 < cl0 and (body2 / rng) > 0.55:
        return (88, "DOWN", "3-Candle Bearish Momentum")
    if uptrend and l2 <= e20 * 1.0005 and cl2 > e20 and cl2 > o2 and (body2 / rng) > 0.52:
        return (85, "UP", "EMA20 Dynamic Support Bounce")
    if downtrend and h2 >= e20 * 0.9995 and cl2 < e20 and cl2 < o2 and (body2 / rng) > 0.52:
        return (85, "DOWN", "EMA20 Dynamic Resistance Rejection")
    return None

def check_result_bg(ticker, direction, entry_dt_ist, msg_id, chat_id):
    try:
        wait_sec = ((entry_dt_ist + timedelta(seconds=66)) - datetime.now(IST)).total_seconds()
        if wait_sec > 0:
            time.sleep(wait_sec)
        df = yf.download(ticker, period="1d", interval="1m", progress=False)
        if df is not None and not df.empty:
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            df.index = pd.to_datetime(df.index, utc=True)
            t_min = entry_dt_ist.astimezone(timezone.utc).replace(second=0, microsecond=0)
            if t_min in df.index:
                op, cl = float(df.loc[t_min]["Open"]), float(df.loc[t_min]["Close"])
                if (direction == "UP" and cl > op) or (direction == "DOWN" and cl < op):
                    send_tg(f"✅ <b>WIN</b> <i>({op:.5f} ➔ {cl:.5f})</i>", chat_id=chat_id, reply_to=msg_id)
                    return
        mtg_ist = entry_dt_ist + timedelta(minutes=1)
        wait_m = ((mtg_ist + timedelta(seconds=66)) - datetime.now(IST)).total_seconds()
        if wait_m > 0:
            time.sleep(wait_m)
        df2 = yf.download(ticker, period="1d", interval="1m", progress=False)
        if df2 is not None and not df2.empty:
            if isinstance(df2.columns, pd.MultiIndex):
                df2.columns = df2.columns.get_level_values(0)
            df2.index = pd.to_datetime(df2.index, utc=True)
            t_min2 = mtg_ist.astimezone(timezone.utc).replace(second=0, microsecond=0)
            if t_min2 in df2.index:
                op2, cl2 = float(df2.loc[t_min2]["Open"]), float(df2.loc[t_min2]["Close"])
                m_win = (direction == "UP" and cl2 > op2) or (direction == "DOWN" and cl2 < op2)
                send_tg(f"✅¹ <b>MTG WIN</b> <i>({op2:.5f} ➔ {cl2:.5f})</i>" if m_win else f"❌ <b>LOSS</b> <i>({op2:.5f} ➔ {cl2:.5f})</i>", chat_id=chat_id, reply_to=msg_id)
    except Exception as e:
        print("Result err:", e)

def fast_scan(pair_list, label, chat_id):
    send_tg(f"⚡ <b>Scanning {label} (All Price Action Pro)...</b>", chat_id=chat_id)
    sample = pair_list.copy()
    random.shuffle(sample)
    tickers = list(set([t for _, t in sample]))
    try:
        raw = yf.download(tickers, period="1d", interval="1m", group_by="ticker", progress=False, threads=True)
    except Exception:
        send_tg("⚠️ Server busy hai, 5 second baad dubara click karein.", chat_id=chat_id)
        return
    best = None
    for display_name, ticker in sample:
        try:
            sub = raw[ticker] if len(tickers) > 1 else raw
            res = evaluate_price_action(sub.dropna())
            if res:
                score, direction, setup = res
                if not best or score > best[0]:
                    best = (score, display_name, ticker, direction, setup)
        except Exception:
            continue
    if best:
        _, display_name, ticker, direction, setup = best
        now_ist = datetime.now(IST)
        entry_dt_ist = (now_ist + timedelta(minutes=(2 if now_ist.second >= 50 else 1))).replace(second=0, microsecond=0)
        msg_id = send_tg(format_msg(display_name, entry_dt_ist.strftime("%H:%M:%S"), direction, setup), chat_id=chat_id)
        if msg_id:
            threading.Thread(target=check_result_bg, args=(ticker, direction, entry_dt_ist, msg_id, chat_id), daemon=True).start()
    else:
        send_tg("⚠️ <b>Abhi kisi pair par A+ Price Action setup nahi bana hai.</b>\n1 minute baad dubara check karein!", chat_id=chat_id)

@app.route("/")
def home():
    if RENDER_URL:
        try:
            requests.get(f"{BASE_URL}/setWebhook?url={RENDER_URL}/webhook", timeout=5)
        except Exception:
            pass
    return f"BRAJESH AI 24/7 FINAL V2 LIVE ({RENDER_URL})"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}
    message = data.get("message", {})
    txt = message.get("text", "").strip()
    cid = message.get("chat", {}).get("id", int(DEFAULT_CHAT_ID))
    if cid not in unlocked:
        if txt == VIP_PASS:
            unlocked.add(cid)
            send_tg("✅ <b>VIP Access Granted!</b> Neeche button dabakar signal lein 👇", chat_id=cid)
        else:
            requests.post(BASE_URL + "/sendMessage", json={"chat_id": cid, "text": "🔒 VIP Bot Locked! Access ke liye Password bhejein:"}, timeout=10)
        return "OK", 200
    if "GET OTC SIGNAL" in txt.upper():
        threading.Thread(target=fast_scan, args=(OTC_PAIRS, "Pocket Option OTC Pairs", cid), daemon=True).start()
    elif "GET SIGNAL" in txt.upper() or "/SIGNAL" in txt.upper():


        threading.Thread(target=fast_scan, args=(REAL_PAIRS, "Real Market Pairs", cid), daemon=True).start()
    elif "/START" in txt.upper():
        send_tg("👑 <b>BRAJESH AI 24/7 Ready!</b>\nNeeche button dabakar signal lein 👇", chat_id=cid)
    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))