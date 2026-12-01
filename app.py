import logging
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

from haniye_persona import generate_reply, reset_session

load_dotenv()

app = Flask(__name__)
CORS(app)


@app.get("/")
def health():
    return jsonify({"status": "ok", "bot": "Haniye Bot"})


@app.post("/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    session_id = str(data.get("session_id") or request.remote_addr or "web_default")

    if not message:
        return jsonify({"reply": "Kuch toh likho yaar 🙄", "messages": ["Kuch toh likho yaar 🙄"]}), 400

    try:
        bubbles = generate_reply(session_id, message)
    except Exception as exc:
        logging.exception("OpenRouter web chat error: %s", exc)
        bubbles = ["Uff thoda network issue aa rha h, ek second baad try kar na 🙄"]

    return jsonify({"reply": "\n".join(bubbles), "messages": bubbles})


@app.post("/reset")
def reset():
    data = request.get_json(silent=True) or {}
    session_id = str(data.get("session_id") or request.remote_addr or "web_default")
    reset_session(session_id)
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
