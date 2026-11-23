import asyncio
import qrcode
from telethon import TelegramClient
from telethon.sessions import StringSession

import config


async def get_string():
    if not config.API_ID or not config.API_HASH:
        print("[ERROR] Please configure API_ID and API_HASH in your .env file first.")
        return

    client = TelegramClient(StringSession(), config.API_ID, config.API_HASH)
    await client.connect()

    if not await client.is_user_authorized():
        qr_login = await client.qr_login()
        qr = qrcode.QRCode()
        qr.add_data(qr_login.url)
        print("[INFO] Scan this QR code in Telegram App (Settings -> Devices):")
        qr.print_ascii(invert=True)
        await qr_login.wait()

    # Retrieve generated base64 session string
    generated_session = client.session.save()
    print("\n" + "=" * 50)
    print("[SUCCESS] Copy the string below and paste into .env (SESSION_STRING):")
    print(generated_session)
    print("=" * 50 + "\n")
    await client.disconnect()


if __name__ == "__main__":
    asyncio.run(get_string())
