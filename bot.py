#!/usr/bin/env python3
# Telegram Phone Duplicate Checker Bot

import os, re, sqlite3, time
import phonenumbers
from phonenumbers.phonenumberutil import NumberParseException
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

DB_PATH = os.environ.get("BOT_DB", "bot_numbers.sqlite")
DEFAULT_REGION = os.environ.get("BOT_DEFAULT_REGION", "MM")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            e164 TEXT,
            raw TEXT,
            user_id INTEGER,
            user_name TEXT,
            ts INTEGER
        );
    """)
    return conn

def record_and_check(e164, raw, user_id, user_name):
    now = int(time.time())
    with db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT user_id, user_name, ts FROM submissions WHERE e164 = ? ORDER BY id ASC LIMIT 1", (e164,))
        first = cur.fetchone()
        cur.execute("INSERT INTO submissions(e164, raw, user_id, user_name, ts) VALUES (?, ?, ?, ?, ?)",
                    (e164, raw, user_id, user_name, now))
        if first:
            return {"user_id": first[0], "user_name": first[1], "ts": first[2]}
        else:
            return None

def normalize_phone(raw, region=DEFAULT_REGION):
    s = re.sub(r"[\s\-()]+", "", raw)
    if not s:
        raise ValueError("empty")
    try:
        num = phonenumbers.parse(s, region)
        if not phonenumbers.is_valid_number(num):
            raise ValueError("invalid")
        return phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.E164)
    except NumberParseException as e:
        raise ValueError(str(e))

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (update.message.text or "").strip()
    if not re.search(r"[+\d][\d\s\-()]{5,}\d", text):
        return
    try:
        e164 = normalize_phone(text)
    except Exception:
        return
    user = update.effective_user
    user_name = user.full_name or user.username or str(user.id)
    info = record_and_check(e164, text, user.id, user_name)
    if info:
        ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(info["ts"]))
        who = info["user_name"] or f"user_id={info['user_id']}"
        await update.message.reply_text(f"{e164} ကို {who} မှ {ts} အချိန်က အသုံးပြုပြီးသားဖြစ်နေပါသည်။")
    else:
        return

def build_app(token: str):
    app = ApplicationBuilder().token(token).rate_limiter(None).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    return app

def main():
    token = os.environ.get("BOT_TOKEN") or ""
    if not token:
        raise SystemExit("Please set BOT_TOKEN environment variable.")
    app = build_app(token)
    print("Bot is running. Press Ctrl+C to stop.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
