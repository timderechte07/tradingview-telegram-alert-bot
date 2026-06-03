import logging
import os
import asyncio
from flask import Flask, request, jsonify
from telegram import Bot
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("alerts.log"),
    ],
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")

if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
    raise EnvironmentError("TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set in .env")

bot = Bot(token=TELEGRAM_BOT_TOKEN)


def parse_alert(data: dict) -> dict:
    """Extract fields from the incoming webhook payload."""
    return {
        "symbol": data.get("symbol", "UNKNOWN"),
        "action": data.get("action", "UNKNOWN").upper(),
        "price": data.get("price", "N/A"),
        "timeframe": data.get("timeframe", ""),
        "message": data.get("message", ""),
    }


def format_message(alert: dict) -> str:
    action_emoji = {"BUY": "🟢", "SELL": "🔴", "CLOSE": "⚪"}.get(alert["action"], "🔔")
    lines = [
        f"{action_emoji} *{alert['action']}* — `{alert['symbol']}`",
        f"💰 Price: `{alert['price']}`",
    ]
    if alert["timeframe"]:
        lines.append(f"⏱ Timeframe: `{alert['timeframe']}`")
    if alert["message"]:
        lines.append(f"📝 {alert['message']}")
    return "\n".join(lines)


async def send_telegram(text: str):
    await bot.send_message(
        chat_id=TELEGRAM_CHAT_ID,
        text=text,
        parse_mode="Markdown",
    )


@app.route("/webhook", methods=["POST"])
def webhook():
    # Optional secret header check
    if WEBHOOK_SECRET:
        incoming = request.headers.get("X-Webhook-Secret", "")
        if incoming != WEBHOOK_SECRET:
            logger.warning("Rejected request: invalid secret")
            return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True)
    if not data:
        logger.warning("Received empty or non-JSON payload")
        return jsonify({"error": "Invalid JSON"}), 400

    logger.info("Alert received: %s", data)

    alert = parse_alert(data)
    text = format_message(alert)

    try:
        asyncio.run(send_telegram(text))
        logger.info("Telegram message sent for %s %s", alert["action"], alert["symbol"])
    except Exception as exc:
        logger.error("Failed to send Telegram message: %s", exc)
        return jsonify({"error": str(exc)}), 500

    return jsonify({"status": "ok"}), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "running"}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    logger.info("Starting webhook server on port %d", port)
    app.run(host="0.0.0.0", port=port)
