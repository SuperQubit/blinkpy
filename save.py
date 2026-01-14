"""Script to download videos from Blink cameras."""
from __future__ import annotations

__version__ = "1.0.1"

import argparse
import asyncio

from datetime import datetime, timedelta
from pathlib import Path
import sys
from typing import Any, cast
from collections.abc import Iterable, Sequence
import logging

from blinkpy.auth import Auth
from blinkpy.blinkpy import Blink
from blinkpy.helpers.util import json_load


import found_cameras as fc

DATE_FORMAT = "%Y/%m/%d %H:%M:%S"
DEFAULT_SINCE_DAYS = 60
DEFAULT_SAVE_DIR = Path(__file__).resolve().parent / "video"
CAMERA_GROUPS: dict[str, Sequence[str]] = {
    "current": fc.current_cameras,
    "historical": fc.historical_cameras,
    "historical_only": fc.historical_only_cameras,
    "total": fc.total_cameras,
    "all": fc.total_cameras,
}


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Download Blink videos with flexible camera selection.",
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help="Show blinkpy version and exit.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Increase output verbosity (show detailed download logs).",
    )
    parser.add_argument(
        "--camera-set",
        choices=sorted(CAMERA_GROUPS.keys()),
        action="append",
        help=(
            "Select one or more predefined camera groups from found_cameras. "
            "Can be passed multiple times."
        ),
    )
    parser.add_argument(
        "-c",
        "--camera",
        action="append",
        help="Add specific camera names (may be repeated).",
    )
    parser.add_argument(
        "--since",
        help=(
            "Timestamp in YYYY/MM/DD HH:MM:SS format. Overrides the default "
            f"which is {DEFAULT_SINCE_DAYS} days ago."
        ),
    )
    parser.add_argument(
        "--stop",
        type=int,
        default=200,
        help="Maximum number of videos to download (default: 200).",
    )
    parser.add_argument(
        "--save-dir",
        default=str(DEFAULT_SAVE_DIR),
        help="Directory where videos will be stored (default: ./video).",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable Blink client's debug logging during download.",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Refresh Blink metadata before downloading.",
    )
    parser.add_argument(
        "--list-cameras",
        action="store_true",
        help="List the resolved camera set and exit without downloading.",
    )
    parser.add_argument(
        "--creds-file",
        default="blink_creds.json",
        help="Path to blink_creds.json (default: ./blink_creds.json).",
    )
    parser.add_argument(
        "--since-days",
        type=int,
        default=DEFAULT_SINCE_DAYS,
        help=(
            "Used when --since is not provided. Computes the timestamp N days "
            "ago (default: 60)."
        ),
    )
    return parser.parse_args()


async def start(creds_path: Path) -> Blink:
    """Initialize Blink session with credentials."""
    if not creds_path.exists():
        raise FileNotFoundError(f"Credentials file not found: {creds_path}")
    blink = Blink()
    # Blink() creates a default Auth instance with a new ClientSession.
    # We must close it before overwriting blink.auth to avoid "Unclosed client session".
    if blink.auth and blink.auth.session:
        await blink.auth.session.close()

    auth = Auth(await json_load(str(creds_path)))
    blink.auth = auth
    await blink.start()
    return blink


def resolve_since(value: str | None, days: int) -> str:
    """Resolve the 'since' timestamp."""
    if value:
        try:
            datetime.strptime(value, DATE_FORMAT)
        except ValueError as exc:  # pragma: no cover - deterministic input
            raise ValueError(
                f"Invalid --since value '{value}'. Expected {DATE_FORMAT}."
            ) from exc
        return value
    return (datetime.now() - timedelta(days=days)).strftime(DATE_FORMAT)


def dedupe(names: Iterable[str]) -> list[str]:
    """Remove duplicates from a list while preserving order."""
    seen: set[str] = set()
    ordered: list[str] = []
    for name in names:
        if name not in seen:
            seen.add(name)
            ordered.append(name)
    return ordered


def resolve_cameras(
    camera_sets: Sequence[str] | None,
    manual_cameras: Sequence[str] | None,
) -> list[str]:
    """Resolve the final list of cameras from sets and manual inputs."""
    ordered: list[str] = []
    if camera_sets:
        for key in camera_sets:
            ordered.extend(CAMERA_GROUPS[key])
    if manual_cameras:
        ordered.extend(manual_cameras)
    return dedupe(ordered)


async def download_videos(
    blink: Blink,
    *,
    save_dir: Path,
    since: str,
    camera: Sequence[str],
    debug: bool,
    stop: int,
) -> None:
    """Execute the video download process."""
    save_dir.mkdir(parents=True, exist_ok=True)
    camera_list = list(camera)
    camera_arg: list[str] | str = (
        camera_list[0] if len(camera_list) == 1 else camera_list
    )
    await blink.download_videos(
        str(save_dir),
        since=since,
        camera=cast(Any, camera_arg),
        debug=debug,
        stop=stop,
    )


async def run_cli(args: argparse.Namespace) -> int:
    """Run the main CLI logic."""
    creds_path = Path(args.creds_file).expanduser().resolve()
    try:
        since = resolve_since(args.since, args.since_days)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2

    if args.version:
        print(f"save.py version: {__version__}")
        # blinkpy.__version__ comes from blinkpy/helpers/constants.py
        # imported as __version__ but shadowed by our local __version__.
        # We need to import it as an alias to avoid conflict.
        from blinkpy.helpers.constants import __version__ as blinkpy_version
        print(f"blinkpy version: {blinkpy_version}")
        return 0

    if args.verbose:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(message)s",
            datefmt="%H:%M:%S",
        )

    cameras = resolve_cameras(args.camera_set, args.camera)
    if not cameras:
        print(
            "No cameras selected. Use --camera-set or --camera to choose targets.",
            file=sys.stderr,
        )
        return 2

    try:
        blink = await start(creds_path)
    except FileNotFoundError as exc:
        print(exc, file=sys.stderr)
        return 2

    try:
        if args.refresh:
            await blink.refresh()

        if args.list_cameras:
            print(f"Resolved cameras ({len(cameras)}):")
            for name in cameras:
                print(f"- {name}")
            return 0

        save_dir = Path(args.save_dir).expanduser()
        print(
            f"Downloading up to {args.stop} videos since {since} "
            f"into {save_dir.resolve()}"
        )
        print(f"Cameras ({len(cameras)}): {', '.join(cameras)}")
        await download_videos(
            blink,
            save_dir=save_dir,
            since=since,
            camera=cameras,
            debug=args.debug,
            stop=args.stop,
        )
        return 0
    finally:
        await blink.auth.session.close()


def main() -> None:
    """Entry point for the script."""
    args = parse_args()
    try:
        exit_code = asyncio.run(run_cli(args))
    except KeyboardInterrupt:  # pragma: no cover - manual interruption
        print("\nDownload interrupted.", file=sys.stderr)
        exit_code = 130
    raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
