import logging
import os
import random
import time

import telebot
from dotenv import load_dotenv

from haniye_persona import get_media_reply, get_reply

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


def send_with_typing(chat_id: int, text: str) -> None:
    bot.send_chat_action(chat_id, "typing")
    time.sleep(random.uniform(0.8, 1.8))
    bot.send_message(chat_id, text)


@bot.message_handler(commands=["start", "help"])
def handle_start(message):
    send_with_typing(
        message.chat.id,
        "Heyy! Main Haniye hu 😊 Batao aaj kya baat karni hai?",
    )


@bot.message_handler(content_types=["photo", "sticker", "voice", "video", "document"])
def handle_media(message):
    send_with_typing(message.chat.id, get_media_reply())


@bot.message_handler(content_types=["text"])
def handle_text(message):
    user_text = message.text or ""
    reply = get_reply(user_text)
    send_with_typing(message.chat.id, reply)


if __name__ == "__main__":
    logging.info("Haniye Bot Telegram polling start ho rahi hai...")
    bot.infinity_polling(timeout=60, long_polling_timeout=60)
