import logging
import os
import random
import time
from typing import List

import telebot
from dotenv import load_dotenv

from haniye_persona import generate_reply, get_media_bubbles, reset_session

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise RuntimeError(
        "TELEGRAM_BOT_TOKEN missing hai! .env file mein apna BotFather token daalein."
    )

bot = telebot.TeleBot(BOT_TOKEN)


def send_human_bubbles(chat_id: int, bubbles: List[str]) -> None:
    """Send 1-3 chat bubbles with realistic length-based typing delays."""
    for idx, text in enumerate(bubbles):
        bot.send_chat_action(chat_id, "typing")
        typing_delay = min(max(len(text) * 0.05, 1.3), 4.5)
        if idx > 0:
            time.sleep(random.uniform(0.4, 0.9))
            bot.send_chat_action(chat_id, "typing")
        time.sleep(typing_delay)
        bot.send_message(chat_id, text)


@bot.message_handler(commands=["start"])
def handle_start(message):
    reset_session(str(message.chat.id))
    send_human_bubbles(
        message.chat.id,
        ["Oye! Kahan gayab tha itne din? 🙄", "Chalo ab aa hi gaye ho toh batao kya scene h"],
    )


@bot.message_handler(commands=["reset"])
def handle_reset(message):
    reset_session(str(message.chat.id))
    send_human_bubbles(
        message.chat.id,
        ["Theek hai, sab bhool gayi main 😌", "Ab fresh start karte hain, bol?"],
    )


@bot.message_handler(content_types=["photo", "sticker", "voice", "audio", "video", "document"])
def handle_media(message):
    bubbles = get_media_bubbles(str(message.chat.id), message.content_type)
    send_human_bubbles(message.chat.id, bubbles)


@bot.message_handler(content_types=["text"])
def handle_text(message):
    user_text = (message.text or "").strip()
    if not user_text:
        return

    try:
        bubbles = generate_reply(str(message.chat.id), user_text)
    except Exception as exc:
        logging.exception("OpenRouter reply error: %s", exc)
        bubbles = ["Uff mera net slow chal rha h shayad 🙄", "Ek minute ruk ke wapas bol na"]

    send_human_bubbles(message.chat.id, bubbles)


if __name__ == "__main__":
    logging.info("Haniye Bot Telegram polling start ho rahi hai...")
    bot.infinity_polling(timeout=60, long_polling_timeout=60)
