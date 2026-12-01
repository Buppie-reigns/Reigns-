import hashlib
import hmac
import logging
import os

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger("reign-whatsapp-bot")

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN", "")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID", "")
APP_SECRET = os.getenv("META_APP_SECRET", "")
GRAPH_API_VERSION = os.getenv("GRAPH_API_VERSION", "v27.0")


@app.get("/")
def home():
    return jsonify({
        "name": "Reign WhatsApp Bot",
        "status": "online",
        "message": "Webhook service is running."
    })


@app.get("/webhook")
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token and hmac.compare_digest(token, VERIFY_TOKEN):
        return challenge or "", 200

    return "Webhook verification failed", 403


def valid_meta_signature(raw_body: bytes) -> bool:
    # During initial local development the secret may not be configured.
    # Configure META_APP_SECRET in production to verify Meta's webhook signature.
    if not APP_SECRET:
        return True

    signature = request.headers.get("X-Hub-Signature-256", "")
    if not signature.startswith("sha256="):
        return False

    expected = hmac.new(
        APP_SECRET.encode("utf-8"),
        raw_body,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(signature[7:], expected)


def make_reply(message_text: str) -> str:
    text = (message_text or "").strip().lower()

    if text in {"hi", "hello", "hey", "habari", "niaje"}:
        return (
            "👋 Hello! Welcome to Reign WhatsApp Bot.\n\n"
            "I'm online and ready to help.\n"
            "Send *menu* to see what I can do."
        )

    if text in {"menu", "help", "start"}:
        return (
            "🤖 *REIGN WHATSAPP BOT*\n\n"
            "1. Send *hello* — greeting\n"
            "2. Send *about* — about this bot\n"
            "3. Send *help* — show this menu\n\n"
            "More features will be added soon."
        )

    if text == "about":
        return (
            "Reign WhatsApp Bot is an automation project "
            "built by Reign Technologies. 🚀"
        )

    return (
        "Thanks for your message! 😊\n"
        "I'm still learning. Send *menu* to see the commands I understand."
    )


def send_whatsapp_message(recipient: str, message_text: str) -> None:
    if not WHATSAPP_TOKEN or not PHONE_NUMBER_ID:
        logger.error("Missing WHATSAPP_TOKEN or PHONE_NUMBER_ID.")
        return

    url = (
        f"https://graph.facebook.com/{GRAPH_API_VERSION}/"
        f"{PHONE_NUMBER_ID}/messages"
    )
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": recipient,
        "type": "text",
        "text": {"preview_url": False, "body": message_text},
    }

    response = requests.post(url, headers=headers, json=payload, timeout=20)
    if not response.ok:
        logger.error("WhatsApp API error %s: %s", response.status_code, response.text)
    response.raise_for_status()


@app.post("/webhook")
def receive_webhook():
    raw_body = request.get_data()

    if not valid_meta_signature(raw_body):
        return "Invalid signature", 401

    data = request.get_json(silent=True) or {}

    try:
        for entry in data.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                for message in value.get("messages", []):
                    sender = message.get("from")
                    message_type = message.get("type")

                    if not sender:
                        continue

                    if message_type == "text":
                        incoming_text = message.get("text", {}).get("body", "")
                        reply = make_reply(incoming_text)
                    else:
                        reply = (
                            "Thanks for contacting Reign WhatsApp Bot! "
                            "For now, I can read text messages. Send *menu* for help."
                        )

                    send_whatsapp_message(sender, reply)

    except requests.RequestException:
        logger.exception("Failed to send WhatsApp reply.")
        # Acknowledge the webhook to avoid repeated delivery loops.
    except Exception:
        logger.exception("Error while processing webhook event.")

    return "EVENT_RECEIVED", 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
