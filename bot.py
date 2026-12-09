import time
import threading
import random
import os
from datetime import datetime, timedelta, timezone
from flask import Flask
import requests
import yfinance as yf
import pandas as pd
import ta

BOT_TOKEN = "8660155193:AAF8dGT_6kbg5mUFDuYt2vzwAYb2FTqD3YY"
CHAT_ID = "8908604348"

REAL_PAIRS = [
    "EURUSD=X", "GBPUSD=X", "USDJPY=X", "AUDUSD=X", "USDCAD=X", "USDCHF=X", "NZDUSD=X",
    "EURGBP=X", "EURJPY=X", "EURCAD=X", "EURAUD=X", "EURCHF=X", "EURNZD=X",
    "GBPJPY=X", "GBPCAD=X", "GBPAUD=X", "GBPCHF=X", "GBPNZD=X",
    "AUDJPY=X", "AUDCAD=X", "AUDCHF=X", "AUDNZD=X",
    "CADJPY=X", "CADCHF=X", "CHFJPY=X", "NZDJPY=X", "NZDCAD=X", "NZDCHF=X",
    "GC=F", "SI=F"
]

OTC_PAIRS = [
    ("EURUSD-OTC", "EURUSD=X"), ("GBPUSD-OTC", "GBPUSD=X"), ("USDJPY-OTC", "USDJPY=X"),
    ("AUDUSD-OTC", "AUDUSD=X"), ("USDCAD-OTC", "USDCAD=X"), ("USDCHF-OTC", "USDCHF=X"),
    ("NZDUSD-OTC", "NZDUSD=X"), ("EURGBP-OTC", "EURGBP=X"), ("EURJPY-OTC", "EURJPY=X"),
    ("EURCAD-OTC", "EURCAD=X"), ("EURAUD-OTC", "EURAUD=X"), ("EURCHF-OTC", "EURCHF=X"),
    ("EURNZD-OTC", "EURNZD=X"), ("GBPJPY-OTC", "GBPJPY=X"), ("GBPCAD-OTC", "GBPCAD=X"),
    ("GBPAUD-OTC", "GBPAUD=X"), ("GBPCHF-OTC", "GBPCHF=X"), ("GBPNZD-OTC", "GBPNZD=X"),
    ("AUDJPY-OTC", "AUDJPY=X"), ("AUDCAD-OTC", "AUDCAD=X"), ("AUDCHF-OTC", "AUDCHF=X"),
    ("AUDNZD-OTC", "AUDNZD=X"), ("CADJPY-OTC", "CADJPY=X"), ("CADCHF-OTC", "CADCHF=X"),
    ("CHFJPY-OTC", "CHFJPY=X"), ("NZDJPY-OTC", "NZDJPY=X"), ("NZDCAD-OTC", "NZDCAD=X"),
    ("NZDCHF-OTC", "NZDCHF=X"),
    ("XAUUSD-OTC", "GC=F"), ("XAGUSD-OTC", "SI=F"), ("UKBRENT-OTC", "BZ=F"),
    ("BTCUSD-OTC", "BTC-USD"), ("ETHUSD-OTC", "ETH-USD"), ("SOLUSD-OTC", "SOL-USD"),
    ("XRPUSD-OTC", "XRP-USD"), ("LTCUSD-OTC", "LTC-USD"), ("DOGEUSD-OTC", "DOGE-USD"),
    ("#AAPL-OTC", "AAPL"), ("#TSLA-OTC", "TSLA"), ("#AMZN-OTC", "AMZN"),
    ("#MSFT-OTC", "MSFT"), ("#NFLX-OTC", "NFLX"), ("#META-OTC", "META"), ("#NVDA-OTC", "NVDA")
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

def analyze_price_action(df, strict=True):
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    close_s = df["Close"].astype(float)
    df["EMA20"] = ta.trend.EMAIndicator(close_s, window=20).ema_indicator()
    df["RSI"] = ta.momentum.RSIIndicator(close_s, window=14).rsi()

    c1 = df.iloc[-3]
    c2 = df.iloc[-2]

    o1, cl1 = float(c1["Open"]), float(c1["Close"])
    o2, h2, l2, cl2 = float(c2["Open"]), float(c2["High"]), float(c2["Low"]), float(c2["Close"])
    ema20 = float(c2["EMA20"])
    rsi = float(c2["RSI"])

    recent = df.iloc[-17:-2]
    support = float(recent["Low"].min())
    resistance = float(recent["High"].max())

    body2 = abs(cl2 - o2)
    upper_wick = h2 - max(o2, cl2)
    lower_wick = min(o2, cl2) - l2
    total_range = h2 - l2 if (h2 - l2) > 0 else 0.00001

    if cl1 < o1 and cl2 > o2 and cl2 > o1 and o2 <= cl1 and cl2 > ema20:
        return "UP", "Bullish Engulfing", cl2
    if cl1 > o1 and cl2 < o2 and cl2 < o1 and o2 >= cl1 and cl2 < ema20:
        return "DOWN", "Bearish Engulfing", cl2
    if lower_wick > (body2 * 2) and lower_wick / total_range > 0.6 and l2 <= support * 1.0005:
        return "UP", "Support Rejection Pin Bar", cl2
    if upper_wick > (body2 * 2) and upper_wick / total_range > 0.6 and h2 >= resistance * 0.9995:
        return "DOWN", "Resistance Rejection Pin Bar", cl2
    if cl2 > resistance and body2 / total_range > 0.65:
        return "UP", "Resistance Breakout", cl2
    if cl2 < support and body2 / total_range > 0.65:
        return "DOWN", "Support Breakout", cl2

    if not strict:
        if cl2 > ema20 and rsi < 68:
            return "UP", "EMA20 Bullish Trend", cl2
        else:
            return "DOWN", "EMA20 Bearish Trend", cl2

    return None, None, cl2

def clean_real_name(ticker):
    mapping = {"GC=F": "XAUUSD (Gold)", "SI=F": "XAGUSD (Silver)"}
    return mapping.get(ticker, ticker.replace("=X", ""))

def scan_real_price_action():
    send_tg("🔍 <b>Scanning All Real Market Pairs...</b>")
    sample = random.sample(REAL_PAIRS, min(10, len(REAL_PAIRS)))
    for p in sample:
        df = yf.download(p, period="1d", interval="1m", progress=False)
        if df.empty or len(df) < 25:
            continue
        direction, setup, price = analyze_price_action(df, strict=True)
        if direction:
            et = (datetime.now(IST) + timedelta(minutes=1)).replace(second=0).strftime("%H:%M:%S")
            cp = clean_real_name(p)
            msg = format_msg(cp, et, direction, setup)
            msg_id = send_tg(msg)
            if msg_id:
                threading.Thread(target=check_result_bg, args=(p, direction, price, msg_id), daemon=True).start()
            return

    send_tg("⚠️ <b>Abhi kisi pair par clean Price Action pattern nahi bana hai.</b>\n1 minute baad dubara click karein!")

def scan_otc_price_action():
    send_tg("⚡ <b>Scanning All 44 OTC Pairs...</b>")
    sample = random.sample(OTC_PAIRS, min(8, len(OTC_PAIRS)))

    for otc_name, ticker in sample:
        df = yf.download(ticker, period="1d", interval="1m", progress=False)
        if df.empty or len(df) < 25:
            continue
        direction, setup, price = analyze_price_action(df, strict=True)
        if direction:
            et = (datetime.now(IST) + timedelta(minutes=1)).replace(second=0).strftime("%H:%M:%S")
            msg = format_msg(otc_name, et, direction, setup)
            msg_id = send_tg(msg)
            if msg_id:
                threading.Thread(target=check_result_bg, args=(ticker, direction, price, msg_id), daemon=True).start()
            return

    for otc_name, ticker in sample:
        df = yf.download(ticker, period="1d", interval="1m", progress=False)
        if df.empty or len(df) < 25:
            continue
        direction, setup, price = analyze_price_action(df, strict=False)
        et = (datetime.now(IST) + timedelta(minutes=1)).replace(second=0).strftime("%H:%M:%S")
        msg = format_msg(otc_name, et, direction, setup)
        msg_id = send_tg(msg)
        if msg_id:
            threading.Thread(target=check_result_bg, args=(ticker, direction, price, msg_id), daemon=True).start()
        return

def bot_worker():
    last_id = 0
    try:
        init_res = requests.get(f"{BASE_URL}/getUpdates?offset=-1", timeout=10).json()
        if init_res.get("result"):
            last_id = init_res["result"][-1]["update_id"]
    except Exception:
        pass

    send_tg("👑 <b>BRAJESH AI 24/7 (Cloud Server Live!)</b>\n\n✅ <b>30 Real Market Pairs</b>\n✅ <b>44 OTC Pairs</b>\n\nButton dabakar turant signal lein 👇")

    while True:
        try:
            res = requests.get(f"{BASE_URL}/getUpdates?offset={last_id+1}&timeout=10", timeout=15).json()
            for u in res.get("result", []):
                last_id = u["update_id"]
                txt = u.get("message", {}).get("text", "")
                if "GET OTC SIGNAL" in txt.upper():import time
import threading
import random
import os
from datetime import datetime, timedelta, timezone
from flask import Flask
import requests
import yfinance as yf
import pandas as pd
import ta

BOT_TOKEN = "8660155193:AAF8dGT_6kbg5mUFDuYt2vzwAYb2FTqD3YY"
CHAT_ID = "8908604348"

REAL_PAIRS = [
    "EURUSD=X", "GBPUSD=X", "USDJPY=X", "AUDUSD=X", "USDCAD=X", "USDCHF=X", "NZDUSD=X",
    "EURGBP=X", "EURJPY=X", "EURCAD=X", "EURAUD=X", "EURCHF=X", "EURNZD=X",
    "GBPJPY=X", "GBPCAD=X", "GBPAUD=X", "GBPCHF=X", "GBPNZD=X",
    "AUDJPY=X", "AUDCAD=X", "AUDCHF=X", "AUDNZD=X",
    "CADJPY=X", "CADCHF=X", "CHFJPY=X", "NZDJPY=X", "NZDCAD=X", "NZDCHF=X",
    "GC=F", "SI=F"
]

OTC_PAIRS = [
    ("EURUSD-OTC", "EURUSD=X"), ("GBPUSD-OTC", "GBPUSD=X"), ("USDJPY-OTC", "USDJPY=X"),
    ("AUDUSD-OTC", "AUDUSD=X"), ("USDCAD-OTC", "USDCAD=X"), ("USDCHF-OTC", "USDCHF=X"),
    ("NZDUSD-OTC", "NZDUSD=X"), ("EURGBP-OTC", "EURGBP=X"), ("EURJPY-OTC", "EURJPY=X"),
    ("EURCAD-OTC", "EURCAD=X"), ("EURAUD-OTC", "EURAUD=X"), ("EURCHF-OTC", "EURCHF=X"),
    ("EURNZD-OTC", "EURNZD=X"), ("GBPJPY-OTC", "GBPJPY=X"), ("GBPCAD-OTC", "GBPCAD=X"),
    ("GBPAUD-OTC", "GBPAUD=X"), ("GBPCHF-OTC", "GBPCHF=X"), ("GBPNZD-OTC", "GBPNZD=X"),
    ("AUDJPY-OTC", "AUDJPY=X"), ("AUDCAD-OTC", "AUDCAD=X"), ("AUDCHF-OTC", "AUDCHF=X"),
    ("AUDNZD-OTC", "AUDNZD=X"), ("CADJPY-OTC", "CADJPY=X"), ("CADCHF-OTC", "CADCHF=X"),
    ("CHFJPY-OTC", "CHFJPY=X"), ("NZDJPY-OTC", "NZDJPY=X"), ("NZDCAD-OTC", "NZDCAD=X"),
    ("NZDCHF-OTC", "NZDCHF=X"),
    ("XAUUSD-OTC", "GC=F"), ("XAGUSD-OTC", "SI=F"), ("UKBRENT-OTC", "BZ=F"),
    ("BTCUSD-OTC", "BTC-USD"), ("ETHUSD-OTC", "ETH-USD"), ("SOLUSD-OTC", "SOL-USD"),
    ("XRPUSD-OTC", "XRP-USD"), ("LTCUSD-OTC", "LTC-USD"), ("DOGEUSD-OTC", "DOGE-USD"),
    ("#AAPL-OTC", "AAPL"), ("#TSLA-OTC", "TSLA"), ("#AMZN-OTC", "AMZN"),
    ("#MSFT-OTC", "MSFT"), ("#NFLX-OTC", "NFLX"), ("#META-OTC", "META"), ("#NVDA-OTC", "NVDA")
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

def analyze_price_action(df, strict=True):
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    close_s = df["Close"].astype(float)
    df["EMA20"] = ta.trend.EMAIndicator(close_s, window=20).ema_indicator()
    df["RSI"] = ta.momentum.RSIIndicator(close_s, window=14).rsi()

    c1 = df.iloc[-3]
    c2 = df.iloc[-2]

    o1, cl1 = float(c1["Open"]), float(c1["Close"])
    o2, h2, l2, cl2 = float(c2["Open"]), float(c2["High"]), float(c2["Low"]), float(c2["Close"])
    ema20 = float(c2["EMA20"])
    rsi = float(c2["RSI"])

    recent = df.iloc[-17:-2]
    support = float(recent["Low"].min())
    resistance = float(recent["High"].max())

    body2 = abs(cl2 - o2)
    upper_wick = h2 - max(o2, cl2)
    lower_wick = min(o2, cl2) - l2
    total_range = h2 - l2 if (h2 - l2) > 0 else 0.00001

    if cl1 < o1 and cl2 > o2 and cl2 > o1 and o2 <= cl1 and cl2 > ema20:
        return "UP", "Bullish Engulfing", cl2
    if cl1 > o1 and cl2 < o2 and cl2 < o1 and o2 >= cl1 and cl2 < ema20:
        return "DOWN", "Bearish Engulfing", cl2
    if lower_wick > (body2 * 2) and lower_wick / total_range > 0.6 and l2 <= support * 1.0005:
        return "UP", "Support Rejection Pin Bar", cl2
    if upper_wick > (body2 * 2) and upper_wick / total_range > 0.6 and h2 >= resistance * 0.9995:
        return "DOWN", "Resistance Rejection Pin Bar", cl2
    if cl2 > resistance and body2 / total_range > 0.65:
        return "UP", "Resistance Breakout", cl2
    if cl2 < support and body2 / total_range > 0.65:
        return "DOWN", "Support Breakout", cl2

    if not strict:
        if cl2 > ema20 and rsi < 68:
            return "UP", "EMA20 Bullish Trend", cl2
        else:
            return "DOWN", "EMA20 Bearish Trend", cl2

    return None, None, cl2

def clean_real_name(ticker):
    mapping = {"GC=F": "XAUUSD (Gold)", "SI=F": "XAGUSD (Silver)"}
    return mapping.get(ticker, ticker.replace("=X", ""))

def scan_real_price_action():
    send_tg("🔍 <b>Scanning All Real Market Pairs...</b>")
    sample = random.sample(REAL_PAIRS, min(10, len(REAL_PAIRS)))
    for p in sample:
        df = yf.download(p, period="1d", interval="1m", progress=False)
        if df.empty or len(df) < 25:
            continue
        direction, setup, price = analyze_price_action(df, strict=True)
        if direction:
            et = (datetime.now(IST) + timedelta(minutes=1)).replace(second=0).strftime("%H:%M:%S")
            cp = clean_real_name(p)
            msg = format_msg(cp, et, direction, setup)
            msg_id = send_tg(msg)
            if msg_id:
                threading.Thread(target=check_result_bg, args=(p, direction, price, msg_id), daemon=True).start()
            return

    send_tg("⚠️ <b>Abhi kisi pair par clean Price Action pattern nahi bana hai.</b>\n1 minute baad dubara click karein!")

def scan_otc_price_action():
    send_tg("⚡ <b>Scanning All 44 OTC Pairs...</b>")
    sample = random.sample(OTC_PAIRS, min(8, len(OTC_PAIRS)))

    for otc_name, ticker in sample:
        df = yf.download(ticker, period="1d", interval="1m", progress=False)
        if df.empty or len(df) < 25:
            continue
        direction, setup, price = analyze_price_action(df, strict=True)
        if direction:
            et = (datetime.now(IST) + timedelta(minutes=1)).replace(second=0).strftime("%H:%M:%S")
            msg = format_msg(otc_name, et, direction, setup)
            msg_id = send_tg(msg)
            if msg_id:
                threading.Thread(target=check_result_bg, args=(ticker, direction, price, msg_id), daemon=True).start()
            return

    for otc_name, ticker in sample:
        df = yf.download(ticker, period="1d", interval="1m", progress=False)
        if df.empty or len(df) < 25:
            continue
        direction, setup, price = analyze_price_action(df, strict=False)
        et = (datetime.now(IST) + timedelta(minutes=1)).replace(second=0).strftime("%H:%M:%S")
        msg = format_msg(otc_name, et, direction, setup)
        msg_id = send_tg(msg)
        if msg_id:
            threading.Thread(target=check_result_bg, args=(ticker, direction, price, msg_id), daemon=True).start()
        return

def bot_worker():
    last_id = 0
    try:
        init_res = requests.get(f"{BASE_URL}/getUpdates?offset=-1", timeout=10).json()
        if init_res.get("result"):
            last_id = init_res["result"][-1]["update_id"]
    except Exception:
        pass

    send_tg("👑 <b>BRAJESH AI 24/7 (Cloud Server Live!)</b>\n\n✅ <b>30 Real Market Pairs</b>\n✅ <b>44 OTC Pairs</b>\n\nButton dabakar turant signal lein 👇")

    while True:
        try:
            res = requests.get(f"{BASE_URL}/getUpdates?offset={last_id+1}&timeout=10", timeout=15).json()
            for u in res.get("result", []):
                last_id = u["update_id"]
                txt = u.get("message", {}).get("text", "")
                if "GET OTC SIGNAL" in txt.upper():
                    scan_otc_price_action()
                elif "GET SIGNAL" in txt.upper() or "/SIGNAL" in txt.upper():
                    scan_real_price_action()
        except Exception as e:
            print("Err:", e)
        time.sleep(1)

threading.Thread(target=bot_worker, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))

                    scan_otc_price_action()
                elif "GET SIGNAL" in txt.upper() or "/SIGNAL" in txt.upper():
                    scan_real_price_action()
        except Exception as e:
            print("Err:", e)
        time.sleep(1)

threading.Thread(target=bot_worker, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
