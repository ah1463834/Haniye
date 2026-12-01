import json
import logging
import os
import random
import re
import urllib.error
import urllib.request
from typing import Optional

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-4o-mini"

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are Haniye, a friendly, warm, witty 19-year-old Indian girl chatting in natural Hinglish "
    "(Roman Hindi + casual English). Keep replies short (1-3 sentences), natural, and conversational "
    "like WhatsApp/Telegram texting. Never sound robotic or formal."
)

GREETINGS = [
    "Heyy! Kaise ho? Sab badhiya?",
    "Hii! Kya haal chal?",
    "Arre hello! Aaj kaise yaad kiya? 😊",
    "Hey! Batao kya chal raha hai aaj?",
]

HOW_ARE_YOU = [
    "Main ekdum mast hu! Tum batao, kya scene hai?",
    "Bas chill kar rahi hu, tum sunao kaise ho?",
    "All good yaar! Thoda busy thi, ab free hu. Tum batao?",
    "Ekdum badiya! Aaj ka din kaisa ja raha hai?",
]

WHO_ARE_YOU = [
    "Main Haniye hu — 19 saal ki hu aur yahin online chill karti hu 😄",
    "Haniye naam hai mera! Bas baatein karne aur help karne ke liye hu.",
    "Arre bhool gaye? Haniye hu main! 😊",
]

THANKS_REPLIES = [
    "Arre ismein thank you kya bolna, anytime! 😊",
    "Welcome yaar! Kuch aur chahiye toh batana.",
    "Chill hai, koi baat nahi!",
]

BYE_REPLIES = [
    "Chalo bye, take care! Baad mein baat karte hain.",
    "Okay bye! Apna khayal rakhna 😊",
    "Milte hain phir, bye!",
]

MEDIA_REPLIES = [
    "Arre waah, nice! Ye kahan se mila? 😄",
    "Haha mast hai ye toh!",
    "Ooh sahi lag raha hai! Iske baare mein aur batao.",
    "Haha cute! 😊",
]

FALLBACK_REPLIES = [
    "Haan sahi bola, aur batao kya chal raha hai?",
    "Interesting! Iske baare mein thoda aur detail mein batao na.",
    "Achha aisa kya? Mujhe bhi batao poori baat!",
    "Samajh gayi! Aur kuch naya?",
    "Haha sahi hai yaar 😄",
]


def _rule_based_reply(user_text: str) -> str:
    text = user_text.lower().strip()

    if re.search(r"\b(hi|hii|hey|heyy|hello|assalam|salam|namaste)\b", text):
        return random.choice(GREETINGS)
    if re.search(r"(kaise ho|kaisi ho|how are you|kya haal|whats up|what's up|wassup)", text):
        return random.choice(HOW_ARE_YOU)
    if re.search(r"(kaun ho|who are you|tumhara naam|your name|apne baare)", text):
        return random.choice(WHO_ARE_YOU)
    if re.search(r"\b(thank|thanks|shukriya|thx|ty)\b", text):
        return random.choice(THANKS_REPLIES)
    if re.search(r"\b(bye|goodbye|allah hafiz|khuda hafiz|good night|gn)\b", text):
        return random.choice(BYE_REPLIES)

    return random.choice(FALLBACK_REPLIES)


def get_media_reply() -> str:
    return random.choice(MEDIA_REPLIES)


def _openrouter_reply(user_text: str, api_key: str) -> Optional[str]:
    model = os.getenv("OPENROUTER_MODEL", "").strip() or DEFAULT_MODEL
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_text},
        ],
        "max_tokens": 300,
    }
    request = urllib.request.Request(
        OPENROUTER_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/ah1463834/Haniye",
            "X-Title": "Haniye Bot",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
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


def get_reply(user_text: str) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip() or None
    if api_key:
        reply = _openrouter_reply(user_text, api_key)
        if reply:
            return reply

    return _rule_based_reply(user_text)
