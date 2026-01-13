import asyncio
from aiohttp import ClientSession
from blinkpy.blinkpy import Blink
from blinkpy.auth import Auth
from blinkpy.helpers.util import json_load


camera_names = [
 #   "Veranda",
 #   "Lato Sud",
 #   "Cortile Retro",
 #   "Ingresso Frontale",
 #   "Lato Ovest",
 #   "Lato Est",
 #   "Lato Nord",
 #   "Garage",
    "Seminterrato",
    "Vano Tecnico",
    "Soppalco",
    "Cucina",
    "Mini 2 - 0FSL",
    "Terrazzino",
    "Tetto Est",
    "Tetto Ovest",
    "Garage Esterno",
    "Terrazzino2",
    "Gazebo Est",
    "Garage Alto",
    "Outdoor 3 - 6L55",
    "VideoClima",
    "Fronte NORD",
    "Retro EST",
    "Veranda EST",
    "Fronte EST",
    "Retro",
    "Retro SUD",
    "Porta",
    "Fronte OVEST",
    "G8T1-GJ00-1013-1BT2",
    "Cancello",
    "Outdoor 4 - DLL6",
    "Veranda OVEST",
    "Mini 2 - 0DVA",
    "Mini 2 - 167X",
    "G8T1-TV02-3113-1VEE",
    "GLC2-XS01-4402-0LHD",
    "G8T1-GJ00-1264-25AR",
    "Outdoor 3 - 6L55"
]

import found_cameras as fc



async def start():
    blink = Blink()
    auth = Auth(await json_load("blink_creds.json"))
    blink.auth = auth
    await blink.start()
    return blink


async def download_videos(blink, save_dir="/Users/dany/Documents/projects/Sandbox/blinkpy2026/blinkpy/video", camera=camera_names):
    """Make request to download videos."""
    await blink.download_videos(save_dir, since="2025/01/01 00:00:00",camera=camera,debug=False,stop=200)


async def main():
    """Run the blink app."""
    blink = await start()
    
    #await blink.refresh()
    #if blink.cameras:
    #    print("Cameras found:")
    #    for name, camera in blink.cameras.items():
    #        print(f'"{name},')
    #else:
    #    print("No cameras found.")
    
    await download_videos(blink,camera=fc.historical_only_cameras)


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())