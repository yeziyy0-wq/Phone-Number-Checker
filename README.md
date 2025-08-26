# Phone Duplicate Checker Telegram Bot

## Features
- Send a phone number → Bot auto-checks
- If number is new → Bot stays silent
- If number already exists → Bot replies who submitted and when (Full Name)

## Setup
```bash
pip install -r requirements.txt
export BOT_TOKEN=123456:ABC...
python bot.py
```

### Windows (PowerShell)
```powershell
$env:BOT_TOKEN="123456:ABC..."
python bot.py
```

## Notes
- SQLite database file `bot_numbers.sqlite` is created automatically.
- Default region = `MM` (Myanmar).
- Numbers are normalized to **E.164** format before saving.
