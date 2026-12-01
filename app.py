import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

from haniye_persona import get_reply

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
    if not message:
        return jsonify({"reply": "Kuch toh likho yaar 😊"}), 400

    reply = get_reply(message)
    return jsonify({"reply": reply})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
