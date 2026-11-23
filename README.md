# Telegram Keyword Forwarder (recognize_keyword)

An asynchronous Telegram userbot built with **Telethon** that listens for incoming text messages in a specified source chat/channel by keyword patterns and safely forwards them to a target channel or chat.

---

## 🚀 Key Features

* **Instant Event Interception:** Real-time message listener via Telegram MTProto protocol using `events.NewMessage`.
* **Message Filtering:**
  * Keyword and word root matching (case-insensitive substring lookup).
  * Text length constraint filtering (`MAX_TEXT_LEN`).
  * Text-only forwarding (media and files are ignored, preserving privacy and bandwidth).
* **Flood Protection & Rate-Limiting:**
  * Message processing queue based on `asyncio.Queue` (sequential dispatch preserving original message order).
  * Configurable delay between message dispatches (`SEND_DELAY`).
  * Automatic `FloodWaitError` handling with backoff and retry mechanism (up to 5 attempts).
* **Server Resilience:** Resilient connection recovery upon network drops without duplicating event handlers.
* **Security:** All tokens, credentials, and sensitive configurations are isolated in `.env` and excluded from version control via `.gitignore`.
* **QR-Code Authorization:** Built-in tool for fast base64 `StringSession` generation without requiring SMS verification codes.

---

## 📁 Project Structure

```text
├── .env                  # Local environment variables & secrets (ignored by git)
├── .env.example          # Template configuration for deployment
├── .gitignore            # Git exclusion rules
├── config.py             # Configuration loader and validator
├── main.py               # Main daemon: event listener & sequential queue worker
├── qr_code.py            # QR-code login utility for generating SESSION_STRING
└── requirements.txt      # Python dependencies
```

---

## 🛠 Installation & Setup

### 1. Clone & Set Up Virtual Environment

```bash
# Navigate to the project directory
cd recoginze_keyword

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Linux/macOS
# .venv\Scripts\activate   # On Windows
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Obtain API_ID and API_HASH

1. Go to the official Telegram portal: [my.telegram.org](https://my.telegram.org).
2. Log in with your phone number.
3. Navigate to **API development tools**.
4. Create an application and copy your `api_id` and `api_hash`.

### 4. Generate SESSION_STRING (Authentication)

1. Create a `.env` file from the example template:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and fill in your `API_ID` and `API_HASH`.
3. Run the QR login utility:
   ```bash
   python qr_code.py
   ```
4. A QR code will be rendered in the terminal. Open Telegram on your phone: **Settings ➔ Devices ➔ Link Desktop Device** and scan the code.
5. After successful login, copy the generated base64 session string into `SESSION_STRING` in your `.env` file.

---

## ⚙️ Environment Variables (`.env`)

| Variable | Description | Example |
| :--- | :--- | :--- |
| `API_ID` | Telegram API App ID | `33379750` |
| `API_HASH` | Telegram API App Hash | `76e827a9b8296ca30773d32a4467e2d9` |
| `SESSION_STRING` | Base64-encoded Telethon string session | `1ApWapzMBu3...` |
| `SOURCE_CHAT` | Source chat or channel to monitor (username or numeric ID) | `kiev_chat` or `-1001234567890` |
| `TARGET_CHANNEL` | Target channel or chat to forward matching messages to | `-1004389136112` |
| `KEYWORDS` | Comma-separated list of keywords or word roots | `дарни,позня,пох,балі,ціл` |
| `MAX_TEXT_LEN` | Maximum message text length allowed | `60` |
| `SEND_DELAY` | Delay in seconds between message dispatches from the queue | `1.0` |

---

## ▶️ Running the Application

### Development Mode:

```bash
python main.py
```

### Background Execution (using `nohup` or `tmux`):

```bash
nohup python3 main.py > bot.log 2>&1 &
```

### Production Deployment via `systemd` (Recommended):

Create a service file at `/etc/systemd/system/tg-forwarder.service`:

```ini
[Unit]
Description=Telegram Keyword Forwarder
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/recoginze_keyword
ExecStart=/path/to/recoginze_keyword/.venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Reload daemon, enable, and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable tg-forwarder
sudo systemctl start tg-forwarder
```

View live logs:

```bash
sudo journalctl -u tg-forwarder -f
```
