# Haniye Bot

Friendly 19-year-old Hinglish persona bot for **Telegram** (`bot.py`) and the **Online Skills Institution** web widget (`app.py` `/chat` endpoint).

## Features
- Natural Hinglish replies (`haniye_persona.py`) with randomized human-like responses
- Optional OpenRouter AI mode (`OPENROUTER_API_KEY` in `.env`) with automatic rule-based fallback
- Typing indicator (`send_chat_action`) and media/sticker reactions in Telegram
- Flask `/chat` API with CORS enabled for website chat widgets

## 1. Local Setup
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# .env mein TELEGRAM_BOT_TOKEN (aur optional OPENROUTER_API_KEY) daalein
python bot.py
```

Website widget (`/chat` API) chalane ke liye:
```bash
python app.py
```

### AI mode (OpenRouter)
`.env` mein `OPENROUTER_API_KEY` daalein. Default model `openai/gpt-4o-mini` hai; badalne ke liye `OPENROUTER_MODEL=provider/model-name` set karein (jaise `anthropic/claude-3.5-haiku`). Key na hone par bot automatic rule-based Hinglish replies par chala jata hai.

## 2. GitHub Par Push Karna
```bash
git init
git add .
git commit -m "Rebuild Haniye Bot for Telegram and Web Widget"
git branch -M main
git remote add origin https://github.com/<your-username>/haniye-bot.git
git push -u origin main
```

> **Note:** `.env` file `.gitignore` mein hai, isliye aapke tokens GitHub par upload nahi honge.

## 3. PythonAnywhere Par Deploy Karna
1. PythonAnywhere Bash console mein repo clone karein:
   ```bash
   git clone https://github.com/<your-username>/haniye-bot.git
   cd haniye-bot
   pip install -r requirements.txt
   ```
2. `.env` file banakar apna `TELEGRAM_BOT_TOKEN` daalein.
3. Telegram bot ke liye Always-on Task mein `python bot.py` run karein, aur Web tab mein WSGI ko `app.py` (`from app import app as application`) par point karein.
