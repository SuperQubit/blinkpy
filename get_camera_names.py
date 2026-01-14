"""Script to discover Blink camera names from video history."""
import asyncio
from datetime import datetime, timedelta
from blinkpy.blinkpy import Blink
from blinkpy.auth import Auth
from blinkpy.helpers.util import json_load


async def main():
    """Discover camera names and save to found_cameras.py."""
    blink = Blink()
    # Load credentials
    try:
        auth_data = await json_load("blink_creds.json")
        blink.auth = Auth(auth_data)
        await blink.start()
    except Exception as e:
        print(f"Failed to login: {e}")
        return

    print("Retrieving video metadata (this may take a moment)...")

    # Check videos from the last 60 days
    since_date = (datetime.now() - timedelta(days=60)).strftime("%Y/%m/%d %H:%M:%S")

    videos = await blink.get_videos_metadata(since=since_date, stop=20)

    camera_names = set()
    for video in videos:
        name = video.get("device_name")
        if name:
            camera_names.add(name)

    sorted_names = sorted(camera_names)

    print("\n--- Camera Names Found ---")
    current_cameras = set(blink.cameras.keys())
    for name in sorted_names:
        is_active = name in current_cameras
        status = " (Currently Active)" if is_active else " (Historical/Renamed)"
        print(f"- {name}{status}")

    # Sort lists
    current_cameras_list = sorted(current_cameras)
    historical_cameras_list = sorted(camera_names)
    total_cameras_list = sorted(current_cameras.union(camera_names))
    historical_only_cameras_list = sorted(camera_names - current_cameras)

    # Save to file
    output_file = "found_cameras.py"
    with open(output_file, "w") as f:
        f.write("# Auto-generated list of cameras\n\n")

        f.write("# Cameras found in video history (last 60 days)\n")
        f.write("historical_cameras = [\n")
        for name in historical_cameras_list:
            f.write(f"    \"{name}\",\n")
        f.write("]\n\n")

        f.write("# Currently active cameras\n")
        f.write("current_cameras = [\n")
        for name in current_cameras_list:
            f.write(f"    \"{name}\",\n")
        f.write("]\n\n")

        f.write("# Historical cameras NOT currently active (Renamed/Removed)\n")
        f.write("historical_only_cameras = [\n")
        for name in historical_only_cameras_list:
            f.write(f"    \"{name}\",\n")
        f.write("]\n\n")

        f.write("# Merged list (Total)\n")
        f.write("total_cameras = [\n")
        for name in total_cameras_list:
            f.write(f"    \"{name}\",\n")
        f.write("]\n")

    print(f"\nSuccessfully saved lists to '{output_file}'")
    print(f"- Current: {len(current_cameras_list)}")
    print(f"- Historical: {len(historical_cameras_list)}")
    print(f"- Historical Only (Inactive): {len(historical_only_cameras_list)}")
    print(f"- Total: {len(total_cameras_list)}")

if __name__ == "__main__":
    asyncio.run(main())
