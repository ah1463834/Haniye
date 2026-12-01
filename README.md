# Haniye Bot

Natural Hinglish persona bot for **Telegram** (`bot.py`) and **Web Chat Widget** (`app.py`), powered by **OpenRouter**.

## Features
- **Haniye persona:** 19-year-old Indian college girl, casual Hinglish, bold/playful, no AI disclaimers
- **Conversation memory:** per-chat sliding window (system prompt + last 14 messages); `/reset` clears it
- **Human-like texting:** typing indicator, length-based delays, `||` double-texting, media reactions
- **OpenRouter AI:** any model via `OPENROUTER_MODEL` (default `openai/gpt-4o-mini`), `TEMPERATURE` configurable
- **Web API:** Flask `/chat` with CORS, per-session memory, `/reset`

## 1. Local Setup
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# .env mein TELEGRAM_BOT_TOKEN aur OPENROUTER_API_KEY daalein
python bot.py
```

Website widget API ke liye:
```bash
python app.py
```
Test: `GET /` health, `POST /chat` with `{"message":"hey","session_id":"abc"}`, `POST /reset`.

## 2. GitHub / 24x7
Repo public hai aur `.github/workflows/keep-alive.yml` har 4 ghante bot ko restart karta hai (free GitHub Actions minutes). Keys GitHub Secrets mein hain; `.env` gitignored hai — kabhi commit na karein.

## 3. Deploy (optional)
PythonAnywhere ya kisi bhi always-on host par repo clone karein, `pip install -r requirements.txt`, `.env` banayein, aur `python bot.py` ko Always-on Task ke liye run karein. Web tab ke liye WSGI: `from app import app as application`.
