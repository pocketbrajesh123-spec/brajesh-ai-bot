import time
import threading
import random
import json
import os
from datetime import datetime, timedelta, timezone
from flask import Flask, request
import requests
import websocket
import yfinance as yf
import pandas as pd

BOT_TOKEN = "8660155193:AAF8dGT_6kbg5mUFDuYt2vzwAYb2FTqD3YY"
DEFAULT_CHAT_ID = "8908604348"
RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL", "")
VIP_PASS = "BRAJESH786"
unlocked = {int(DEFAULT_CHAT_ID)}

PO_WS_URL = "wss://api-eu.po.market/socket.io/?EIO=4&transport=websocket"
PO_AUTH = '42["auth",{"sessionToken":"72c4122f8632673ac73c5d2ffa75958c","uid":"145827161","lang":"en","currentUrl":"cabinet/demo-quick-high-low","isChart":1}]'

REAL_PAIRS = [
    ("EURUSD", "EURUSD=X"), ("GBPUSD", "GBPUSD=X"), ("USDJPY", "USDJPY=X"),
    ("AUDUSD", "AUDUSD=X"), ("USDCAD", "USDCAD=X"), ("USDCHF", "USDCHF=X"),
    ("NZDUSD", "NZDUSD=X"), ("EURGBP", "EURGBP=X"), ("EURJPY", "EURJPY=X"),
    ("GBPJPY", "GBPJPY=X"), ("AUDJPY", "AUDJPY=X"), ("XAUUSD", "GC=F")
]

OTC_ASSETS = [
    ("EURUSD-OTC", "EURUSD_otc"), ("GBPUSD-OTC", "GBPUSD_otc"), ("USDJPY-OTC", "USDJPY_otc"),
    ("AUDUSD-OTC", "AUDUSD_otc"), ("USDCAD-OTC", "USDCAD_otc"), ("USDCHF-OTC", "USDCHF_otc"),
    ("NZDUSD-OTC", "NZDUSD_otc"), ("EURGBP-OTC", "EURGBP_otc"), ("EURJPY-OTC", "EURJPY_otc"),
    ("AUDCAD-OTC", "AUDCAD_otc"), ("GBPJPY-OTC", "GBPJPY_otc"), ("AUDJPY-OTC", "AUDJPY_otc"),
    ("XAUUSD-OTC", "XAUUSD_otc"), ("BTCUSD-OTC", "BTCUSD_otc")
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

def fetch_po_otc_candles(asset, count=65):
    candles, done = [], threading.Event()
    def on_open(ws):
        ws.send("40")
    def on_message(ws, message):
        nonlocal candles
        if message == "2":
            ws.send("3")
        elif message.startswith("40"):
            ws.send(PO_AUTH)
        elif "auth/success" in message:
            ws.send("42" + json.dumps(["changeSymbol", {"asset": asset, "period": 60}]))
            ws.send("42" + json.dumps(["loadHistoryPeriod", {"asset": asset, "index": int(time.time()), "time": int(time.time()), "offset": count * 60, "period": 60}]))
        elif "loadHistoryPeriod" in message or "history" in message.lower():
            try:
                raw = json.loads(message[2:])[1]
                data = raw.get("data", raw) if isinstance(raw, dict) else raw
                if isinstance(data, list) and len(data) > 10:
                    candles = data
            except Exception:
                pass
            if candles:
                done.set()
                ws.close()
    try:
        ws = websocket.WebSocketApp(
            PO_WS_URL,
            header=["Origin: https://pocketoption.com", "User-Agent: Mozilla/5.0"],
            on_open=on_open,
            on_message=on_message
        )
        threading.Thread(target=ws.run_forever, daemon=True).start()
        done.wait(timeout=4.0)
        ws.close()
    except Exception:
        pass
    if not candles:
        return None
    rows = []
    for c in candles:
        if isinstance(c, dict):
            rows.append({"time": int(c.get("time", 0)), "Open": float(c.get("open", 0)), "High": float(c.get("high", 0)), "Low": float(c.get("low", 0)), "Close": float(c.get("close", 0))})
        elif isinstance(c, list) and len(c) >= 5:
            rows.append({"time": int(c[0]), "Open": float(c[1]), "High": float(c[4]), "Low": float(c[3]), "Close": float(c[2])})
    return pd.DataFrame(rows).sort_values("time").drop_duplicates("time").reset_index(drop=True) if len(rows) >= 25 else None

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

def check_otc_result_bg(asset, direction, entry_dt_ist, msg_id, chat_id):
    try:
        expiry_ist = entry_dt_ist + timedelta(seconds=65)
        wait_s = (expiry_ist - datetime.now(IST)).total_seconds()
        if wait_s > 0:
            time.sleep(wait_s)
        target_ts = int(entry_dt_ist.timestamp())
        df = fetch_po_otc_candles(asset, count=15)
        if df is not None:
            match = df[df["time"] == target_ts]
            if not match.empty:
                op, cl = float(match.iloc[0]["Open"]), float(match.iloc[0]["Close"])
                win = (direction == "UP" and cl > op) or (direction == "DOWN" and cl < op)
                if win:
                    send_tg(f"✅ <b>WIN</b> <i>({op:.5f} ➔ {cl:.5f})</i>", chat_id=chat_id, reply_to=msg_id)
                    return
        mtg_ist = entry_dt_ist + timedelta(minutes=1)
        wait_m = ((mtg_ist + timedelta(seconds=65)) - datetime.now(IST)).total_seconds()
        if wait_m > 0:
            time.sleep(wait_m)
        mtg_ts = int(mtg_ist.timestamp())
        df2 = fetch_po_otc_candles(asset, count=15)
        if df2 is not None:
            match2 = df2[df2["time"] == mtg_ts]
            if not match2.empty:
                op2, cl2 = float(match2.iloc[0]["Open"]), float(match2.iloc[0]["Close"])
                m_win = (direction == "UP" and cl2 > op2) or (direction == "DOWN" and cl2 < op2)
                send_tg(f"✅¹ <b>MTG WIN</b> <i>({op2:.5f} ➔ {cl2:.5f})</i>" if m_win else f"❌ <b>LOSS</b> <i>({op2:.5f} ➔ {cl2:.5f})</i>", chat_id=chat_id, reply_to=msg_id)
    except Exception as e:
        print("OTC result err:", e)

def scan_live_otc(chat_id):
    send_tg("⚡ <b>Scanning Real Pocket Option OTC Live Candles...</b>", chat_id=chat_id)
    sample = OTC_ASSETS.copy()
    random.shuffle(sample)
    for display_name, asset in sample:
        df = fetch_po_otc_candles(asset, count=60)
        res = evaluate_price_action(df)
        if res:
            _, direction, setup = res
            now_ist = datetime.now(IST)
            add_min = 2 if now_ist.second >= 50 else 1
            entry_dt_ist = (now_ist + timedelta(minutes=add_min)).replace(second=0, microsecond=0)
            msg = format_msg(display_name, entry_dt_ist.strftime("%H:%M:%S"), direction, setup)
            msg_id = send_tg(msg, chat_id=chat_id)
            if msg_id:
                threading.Thread(target=check_otc_result_bg, args=(asset, direction, entry_dt_ist, msg_id, chat_id), daemon=True).start()
            return
    send_tg("⚠️ <b>Abhi kisi OTC pair par A+ Price Action setup nahi bana hai.</b>\n1 minute baad dubara check karein!", chat_id=chat_id)

def check_real_result_bg(ticker, direction, entry_dt_ist, msg_id, chat_id):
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
        print("Real result err:", e)

def scan_real_market(chat_id):
    send_tg("🔍 <b>Scanning Real Market Pairs (All Price Action Pro)...</b>", chat_id=chat_id)
    sample = REAL_PAIRS.copy()
    random.shuffle(sample)
    tickers = list(set([t for _, t in sample]))
    try:
        raw = yf.download(tickers, period="1d", interval="1m", group_by="ticker", progress=False, threads=True)
    except Exception:
        send_tg("⚠️ Market server busy hai, 5 second baad dubara click karein.", chat_id=chat_id)
        return
    for display_name, ticker in sample:
        try:
            sub = raw[ticker] if len(tickers) > 1 else raw
            res = evaluate_price_action(sub.dropna())
            if res:
                _, direction, setup = res
                now_ist = datetime.now(IST)
                entry_dt_ist = (now_ist + timedelta(minutes=(2 if now_ist.second >= 50 else 1))).replace(second=0, microsecond=0)
                msg_id = send_tg(format_msg(display_name, entry_dt_ist.strftime("%H:%M:%S"), direction, setup), chat_id=chat_id)
                if msg_id:
                    threading.Thread(target=check_real_result_bg, args=(ticker, direction, entry_dt_ist, msg_id, chat_id), daemon=True).start()
                return
        except Exception:
            continue
    send_tg("⚠️ <b>Abhi kisi Real Market pair par A+ Price Action setup nahi bana hai.</b>", chat_id=chat_id)

@app.route("/")
def home():
    if RENDER_URL:
        try:
            requests.get(f"{BASE_URL}/setWebhook?url={RENDER_URL}/webhook", timeout=5)
        except Exception:
            pass
    return f"BRAJESH AI 24/7 REAL PO OTC API + VIP LOCK LIVE ({RENDER_URL})"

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
        threading.Thread(target=scan_live_otc, args=(cid,), daemon=True).start()
    elif "GET SIGNAL" in txt.upper() or "/SIGNAL" in txt.upper():
        threading.Thread(target=scan_real_market, args=(cid,), daemon=True).start()
    elif "/START" in txt.upper():
        send_tg("👑 <b>BRAJESH AI 24/7 Real Pocket Option OTC Live!</b>\nNeeche button dabakar signal lein 👇", chat_id=cid)
    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))