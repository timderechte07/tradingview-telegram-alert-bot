# TradingView → Telegram Alert Bot

Receives TradingView webhook alerts and forwards them as formatted messages to a Telegram channel.

## How it works

```
TradingView Alert → POST /webhook → Flask server → Telegram Bot API → Your channel
```

## Setup

### 1. Create a Telegram Bot

1. Open Telegram and message [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow the prompts
3. Copy the **bot token** (looks like `123456789:ABCdef...`)

### 2. Get your Chat ID

- **Channel**: Add the bot as an admin to your channel, then send a message. Use [@username_to_id_bot](https://t.me/username_to_id_bot) or the Telegram API to find the chat ID (channel IDs start with `-100`)
- **Group**: Add the bot to the group and do the same
- **Private chat**: Message the bot directly, then call `https://api.telegram.org/bot<TOKEN>/getUpdates`

### 3. Install dependencies

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env`:

```env
TELEGRAM_BOT_TOKEN=123456789:ABCdefGhIJKlmNoPQRsTUVwxYZ
TELEGRAM_CHAT_ID=-1001234567890
WEBHOOK_SECRET=pick_a_random_secret   # optional but recommended
PORT=5000
```

### 5. Run the bot

```bash
python bot.py
```

The server listens on `http://0.0.0.0:5000/webhook`.

### 6. Expose locally with ngrok (for testing)

```bash
ngrok http 5000
```

Copy the `https://xxxx.ngrok.io` URL — you'll need it in TradingView.

## TradingView Alert Setup

In TradingView, open an alert and set:

- **Webhook URL**: `https://your-domain.com/webhook`
- Add header `X-Webhook-Secret: your_secret_here` (if you set `WEBHOOK_SECRET`)
- **Message** (JSON body):

```json
{
  "symbol": "{{ticker}}",
  "action": "BUY",
  "price": "{{close}}",
  "timeframe": "{{interval}}",
  "message": "EMA crossover confirmed"
}
```

### Supported `action` values

| Value   | Emoji | Use case          |
|---------|-------|-------------------|
| `BUY`   | 🟢    | Long entry signal |
| `SELL`  | 🔴    | Short / exit long |
| `CLOSE` | ⚪    | Close position    |
| anything else | 🔔 | Generic alert |

## Example Telegram message

```
🟢 BUY — `BTCUSDT`
💰 Price: `67432.50`
⏱ Timeframe: `1h`
📝 EMA crossover confirmed
```

## Endpoints

| Method | Path      | Description              |
|--------|-----------|--------------------------|
| POST   | `/webhook`| Receives TradingView alert |
| GET    | `/health` | Health check             |

## Deploying to a server

Any server with Python works (VPS, Railway, Render, Fly.io). Make sure port 5000 (or your `PORT`) is accessible and set your environment variables there instead of using `.env`.
