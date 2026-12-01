import os
import requests
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder=".", static_url_path="")

# CORS: restrict this to your actual frontend domain in production, e.g.
# CORS(app, resources={r"/api/*": {"origins": "https://yourdomain.com"}})
CORS(app)

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-sonnet-4-6"

# Basic abuse guardrails
MAX_MESSAGES = 40
MAX_MESSAGE_CHARS = 4000
MAX_SYSTEM_CHARS = 4000


@app.route("/api/chat", methods=["POST"])
def chat():
    if not ANTHROPIC_API_KEY:
        return jsonify({"error": "Server is missing ANTHROPIC_API_KEY"}), 500

    data = request.get_json(silent=True) or {}
    system = data.get("system", "")
    messages = data.get("messages", [])

    # --- validation ---
    if not isinstance(system, str) or len(system) > MAX_SYSTEM_CHARS:
        return jsonify({"error": "Invalid system prompt"}), 400

    if not isinstance(messages, list) or len(messages) == 0:
        return jsonify({"error": "messages must be a non-empty array"}), 400

    if len(messages) > MAX_MESSAGES:
        messages = messages[-MAX_MESSAGES:]  # keep it bounded

    cleaned = []
    for m in messages:
        if not isinstance(m, dict):
            continue
        role = m.get("role")
        content = m.get("content")
        if role not in ("user", "assistant") or not isinstance(content, str):
            continue
        cleaned.append({"role": role, "content": content[:MAX_MESSAGE_CHARS]})

    if not cleaned:
        return jsonify({"error": "No valid messages"}), 400

    try:
        resp = requests.post(
            ANTHROPIC_URL,
            headers={
                "Content-Type": "application/json",
                "x-api-key": ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01",
            },
            json={
                "model": MODEL,
                "max_tokens": 1000,
                "system": system,
                "messages": cleaned,
            },
            timeout=30,
        )
    except requests.RequestException as e:
        return jsonify({"error": f"Upstream request failed: {e}"}), 502

    if resp.status_code != 200:
        return jsonify({"error": "Anthropic API error", "detail": resp.text}), resp.status_code

    upstream = resp.json()
    text_blocks = [b.get("text", "") for b in upstream.get("content", []) if b.get("type") == "text"]
    reply = "\n".join(text_blocks).strip() or "Sorry, I didn't catch that — mind trying again?"

    return jsonify({"reply": reply})


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"ok": True})


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
