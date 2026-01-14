"""Script to start a Blink Live View proxy."""
import argparse
import asyncio
from blinkpy.blinkpy import Blink
from blinkpy.auth import Auth
from blinkpy.helpers.util import json_load
import found_cameras as fc


async def main():
    """Start Blink Live View proxy for a specified camera."""
    blink = Blink()
    # Load credentials
    try:
        auth_data = await json_load("blink_creds.json")
        blink.auth = Auth(auth_data)
        await blink.start()
    except Exception as e:
        print(f"Failed to login: {e}")
        return

    parser = argparse.ArgumentParser(description="Start Blink Live View")
    parser.add_argument("name", nargs="?", help="Name of the camera")
    parser.add_argument(
        "--port",
        type=int,
        default=0,
        help="Port to bind the stream to (default: random)",
    )
    args = parser.parse_args()

    # Filter for active cameras only, and prefer FC cameras if available
    camera_name = None
    if fc.current_cameras:
        camera_name = fc.current_cameras[0]

    # If user provided a camera name argument, use that
    if args.name:
        # Verify it exists
        if args.name in blink.cameras:
            camera_name = args.name
        else:
            print(f"Error: Camera '{args.name}' not found.")
            print("Available cameras:")
            for name in blink.cameras:
                print(f"- {name}")
            return

    if not camera_name:
        print("No cameras available.")
        return

    camera = blink.cameras[camera_name]
    print(f"Starting live view for '{camera_name}'...")

    try:
        # Initialize the livestream proxy
        stream = await camera.init_livestream()
        await stream.start(port=args.port)

        print("\nLive View Proxy Running!")
        print(f"Stream URL: {stream.url}")
        print("\nYou can open this URL in VLC or another media player.")
        print("Press Ctrl+C to stop.")

        # Keep the script running to maintain the proxy.
        # The 'feed' method actually handles the connection to Blink
        # and forwarding to clients.
        await stream.feed()

    except NotImplementedError:
        # Fallback for cameras that might just return a direct RTSP link (rare now)
        try:
            link = await camera.get_liveview()
            print(f"\nDirect Live View URL: {link}")
        except Exception as e:
            print(f"Error getting direct link: {e}")
    except Exception as e:
        print(f"Error starting livestream: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStopped.")
