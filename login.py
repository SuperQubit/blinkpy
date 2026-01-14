"""Script to handle Blink initial login and 2FA."""
import asyncio
import os
from aiohttp import ClientSession
from dotenv import load_dotenv
from blinkpy.blinkpy import Blink
from blinkpy.auth import BlinkTwoFARequiredError
from blinkpy.auth import Auth


async def start():
    """Start the Blink login process and handle 2FA if needed."""
    load_dotenv()
    blink = Blink(session=ClientSession())

    username = os.getenv("BLINK_USERNAME")
    password = os.getenv("BLINK_PASSWORD")

    if not username or not password:
        print("Error: BLINK_USERNAME and BLINK_PASSWORD must be set in .env file")
        return None

    auth = Auth({"username": username, "password": password}, no_prompt=True)
    blink.auth = auth
    try:
        await blink.start()
    except BlinkTwoFARequiredError:
        await blink.prompt_2fa()

    print(f"Login successful! Account ID: {blink.account_id}")

    # Save credentials for future use
    await blink.save("blink_creds.json")
    print("Credentials saved to blink_creds.json")

    # List cameras to verify access
    await blink.refresh()
    if blink.cameras:
        print("Cameras found:")
        for name, camera in blink.cameras.items():
            print(f"- {name} (Status: {camera.arm})")
    else:
        print("No cameras found.")

    return blink

blink = asyncio.run(start())

