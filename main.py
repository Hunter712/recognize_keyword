import asyncio
import logging
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.errors import FloodWaitError

import config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("forwarder")

client = TelegramClient(
    StringSession(config.SESSION_STRING),
    config.API_ID,
    config.API_HASH,
    use_ipv6=False,
    connection_retries=None
)


async def sender_worker(target, queue: asyncio.Queue):
    """
    Background worker that sequentially forwards messages from the queue.
    Prevents flood bans, guarantees message order, and handles FloodWait.
    """
    logger.info("Sender worker started.")
    while True:
        text, msg_id = await queue.get()
        sent = False
        max_retries = 5

        for attempt in range(1, max_retries + 1):
            try:
                await client.send_message(target, text)
                logger.info(f"[FORWARDED] Message ID {msg_id} successfully sent.")
                sent = True
                break
            except FloodWaitError as e:
                logger.warning(f"FloodWaitError: sleeping {e.seconds}s for message ID {msg_id}")
                await asyncio.sleep(e.seconds)
            except Exception as e:
                logger.error(f"[ERROR] Failed to forward message ID {msg_id} (attempt {attempt}/{max_retries}): {e}")
                await asyncio.sleep(2)

        if not sent:
            logger.error(f"[DROPPED] Message ID {msg_id} could not be sent after {max_retries} attempts.")

        queue.task_done()
        if config.SEND_DELAY > 0:
            await asyncio.sleep(config.SEND_DELAY)


async def main():
    if not config.API_ID or not config.API_HASH or not config.SESSION_STRING:
        logger.error("API_ID, API_HASH, or SESSION_STRING is missing in .env configuration.")
        return

    logger.info("Initializing client...")
    queue = asyncio.Queue()

    while True:
        try:
            await client.start()
            source = await client.get_entity(config.SOURCE_CHAT)
            target = await client.get_entity(config.TARGET_CHANNEL)
            logger.info(f"Connected. Source: {source.id}, Target: {target.id}")
            break
        except Exception as e:
            logger.error(f"[ERROR] Startup connection failed: {e}. Retrying in 10s...")
            await asyncio.sleep(10)

    # Start sender queue worker
    worker_task = asyncio.create_task(sender_worker(target, queue))

    @client.on(events.NewMessage(chats=source.id))
    async def handle_message(event):
        text = event.raw_text or ""
        if 0 < len(text) < config.MAX_TEXT_LEN:
            text_lower = text.lower()
            if any(word in text_lower for word in config.KEYWORDS):
                logger.info(f"[MATCH] Enqueuing message ID {event.id}: {text}")
                await queue.put((text, event.id))

    logger.info(f"Listener active. Keywords: {config.KEYWORDS}. Max text len: {config.MAX_TEXT_LEN}")

    while True:
        try:
            await client.run_until_disconnected()
            logger.warning("Client disconnected. Reconnecting...")
            await client.connect()
        except Exception as e:
            logger.error(f"[ERROR] Disconnected: {e}. Re-engaging in 10s...")
            await asyncio.sleep(10)


if __name__ == "__main__":
    asyncio.run(main())
