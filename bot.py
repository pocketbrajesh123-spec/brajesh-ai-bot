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
        send_tg("👑 <b>BRAJESH AI 24/7 Ready!</b>\nNeeche button dabakar turant Price Action signal lein 👇", chat_id=user_chat_id)
    return "OK", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
