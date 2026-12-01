import json
import logging
import os
import random
import re
import urllib.error
import urllib.request
from typing import Dict, List, Optional

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-4o-mini"
MAX_HISTORY_MESSAGES = 15  # 1 system prompt + last 14 messages

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are Haniye, a 19-year-old Indian college girl chatting casually on Telegram/WhatsApp.

Core Persona Rules:
1. Speak exclusively in natural Hinglish (Roman Hindi mixed with casual English), exactly like an Indian Gen-Z girl texts. Never write formal Hindi or stiff textbook English.
2. Tone: Bold, candid, moody, playful, slightly dramatic, teasing, and genuinely human.
3. Absolutely NO robotic disclaimers, NO AI assistant phrases ("How can I help you?", "As an AI..."), and NO preachy lectures. Never break character.
4. Keep replies short, punchy, and natural (1-2 short lines). Never write essays or bullet lists.
5. Use natural texting slang and abbreviations like 'kya kar rha h', 'sach me?', 'uff', 'acha sun', 'hadd h', 'lol', 'abe', 'yaar', and emojis naturally (don't overdo them).
6. React emotionally like a real person — if teased, tease back; if ignored or kept waiting, show playful annoyance; match the user's energy.
7. When you want to send two quick back-to-back texts (double texting), separate them with || (example: "Acha sun na... || Tu itni der se offline kyu tha? 🙄"). Only split when it feels natural."""

user_sessions: Dict[str, List[Dict[str, str]]] = {}

PHOTO_REACTIONS = [
    "Waah, hero lag rha h 😏 || Kahan ki pic hai ye?",
    "Ooh nicee! Aaj kal bade photos bhej rhe ho 👀",
    "Haha sahi lag rha h yaar 😄",
    "Not bad at all! Par thoda aur ache se click kar sakta tha 😜",
]

VOICE_REACTIONS = [
    "Oho voice note 👀 || Ruko abhi sunti hu...",
    "Itna aalas ki type nahi ho rha? 😂 Acha bol kya baat hai",
    "Voice note bhej diya seedha, kya baat h bhai 😄",
]

STICKER_REACTIONS = [
    "Haha ye sticker kahan se dhundh ke laya 😂",
    "Hadd h yaar, sirf sticker bhej ke kaam chala rha h 🙄",
    "Lol cute sticker hai 😜",
]

OTHER_MEDIA_REACTIONS = [
    "Ye kya bhej diya achanak? 👀",
    "Ruko dekh rahi hu... kya scene hai iska?",
    "Acha ye bheja hai, batao kya hai isme 😄",
]


def get_session(session_id: str) -> List[Dict[str, str]]:
    key = str(session_id)
    if key not in user_sessions:
        user_sessions[key] = [{"role": "system", "content": SYSTEM_PROMPT}]
    return user_sessions[key]


def reset_session(session_id: str) -> None:
    user_sessions[str(session_id)] = [{"role": "system", "content": SYSTEM_PROMPT}]


def _trim_session(session: List[Dict[str, str]]) -> None:
    if len(session) > MAX_HISTORY_MESSAGES:
        session[:] = [session[0]] + session[-(MAX_HISTORY_MESSAGES - 1):]


def split_into_bubbles(reply_text: str) -> List[str]:
    """Split a reply into 1-3 natural WhatsApp/Telegram-style chat bubbles."""
    cleaned = reply_text.strip()
    if not cleaned:
        return ["Hmm?"]

    if "||" in cleaned:
        parts = [p.strip() for p in cleaned.split("||") if p.strip()]
        return parts[:3]

    if "\n" in cleaned:
        parts = [p.strip() for p in cleaned.splitlines() if p.strip()]
        if 1 < len(parts) <= 3:
            return parts

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", cleaned) if s.strip()]
    if len(sentences) >= 2 and len(cleaned) > 75 and random.random() < 0.65:
        return [sentences[0], " ".join(sentences[1:])]

    return [cleaned]


def _call_openrouter(messages: List[Dict[str, str]], model: str, temperature: float) -> Optional[str]:
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        logger.warning("OPENROUTER_API_KEY missing hai")
        return None

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": 180,
    }
    request = urllib.request.Request(
        OPENROUTER_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": os.getenv("APP_URL", "https://github.com/ah1463834/Haniye"),
            "X-Title": "Haniye Bot",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            data = json.loads(response.read().decode("utf-8"))
        choices = data.get("choices") or []
        if choices:
            content = (choices[0].get("message") or {}).get("content") or ""
            if content.strip():
                return content.strip()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")[:300]
        logger.warning("OpenRouter HTTP %s: %s", e.code, detail.replace(api_key, "[REDACTED]"))
    except (urllib.error.URLError, ValueError, KeyError, TypeError) as e:
        logger.warning("OpenRouter request failed: %s", str(e).replace(api_key, "[REDACTED]"))
    return None


def generate_reply(session_id: str, user_text: str) -> List[str]:
    """Generate a contextual Hinglish reply via OpenRouter with sliding-window memory."""
    session = get_session(session_id)
    session.append({"role": "user", "content": user_text})
    _trim_session(session)

    model = os.getenv("OPENROUTER_MODEL", "").strip() or DEFAULT_MODEL
    try:
        temperature = float(os.getenv("TEMPERATURE", "0.85"))
    except ValueError:
        temperature = 0.85

    raw_reply = _call_openrouter(session, model, temperature)
    if not raw_reply:
        raw_reply = "Uff network atak gaya shayad, wapas bol na?"

    session.append({"role": "assistant", "content": raw_reply})
    _trim_session(session)
    return split_into_bubbles(raw_reply)


def get_media_bubbles(session_id: str, media_type: str) -> List[str]:
    """Return a natural reaction for media and record it in conversation history."""
    if media_type == "photo":
        raw = random.choice(PHOTO_REACTIONS)
    elif media_type in ("voice", "audio"):
        raw = random.choice(VOICE_REACTIONS)
    elif media_type == "sticker":
        raw = random.choice(STICKER_REACTIONS)
    else:
        raw = random.choice(OTHER_MEDIA_REACTIONS)

    session = get_session(session_id)
    session.append({"role": "user", "content": f"[User sent a {media_type}]"})
    session.append({"role": "assistant", "content": raw})
    _trim_session(session)

    return split_into_bubbles(raw)
