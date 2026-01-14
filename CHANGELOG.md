# Changelog

All notable changes to this project will be documented in this file.

## [1.0.2] - 2026-01-14

### Changed
- **Code Quality**: Sweeping refactor of all auxiliary scripts (`get_camera_names.py`, `live_view.py`, `login.py`) to pass Ruff linting.
  - Added module and function docstrings.
  - Resolved all formatting and line length warnings.

## [1.0.1] - 2026-01-14

### Changed
- **Code Quality**: Refactored `save.py` to comply with PEP 8 and Ruff standards.
  - Added missing docstrings to public module and functions.
  - Fixed line length violations.
  - Optimized imports.

## [1.0.0] - 2026-01-14

### Added
- **Live View**: Implemented `live_view.py` script to stream camera feed via RTSP proxy to a local TCP port.
  - Added `init_livestream` and `BlinkLiveStream` class support in `blinkpy` library.
  - Fixed `IncompleteReadError` in `livestream.py` by using `readexactly` for robust packet handling.
- **Camera Discovery**: Created `get_camera_names.py` to scan video history (last 60 days) and discover all cameras, including historical/renamed ones.
  - Generates `found_cameras.py` with categorized lists: `current_cameras`, `historical_cameras`, `historical_only_cameras`, and `total_cameras`.
- **Save Script**: Enhanced `save.py` with CLI arguments:
  - `--camera-set`: Download by category (current, historical, etc.).
  - `--since`: Download videos since a specific date.
  - `--version`: Display script version.
  - `--verbose`: Detailed download logs.
- **Documentation**: Added `doc/user_manual.md` detailing setup, authentication, and script usage.
- **Authentication**: Enhanced `login.py` to support `.env` file for credentials and save session to `blink_creds.json` for reuse.
- **Dependencies**: Added `python-dotenv` for secure environment variable management.

### Fixed
- **Date Filtering**: Fixed logic in `blinkpy.py` where the API returned videos older than the requested `since` parameter; implemented client-side filtering and early stopping.
- **Session Leaks**: Fixed "Unclosed client session" errors in `save.py`.
- **Login Error**: Fixed "An app update is required" error by updating `app_version` in `blinkpy/api.py` to `51.0` (matching recent iOS app version).
- **Missing Import**: Resolved `NameError: BlinkTwoFARequiredError` in `login.py`.

### Changed
- **Git**: Updated `.gitignore` to exclude sensitive files (`.env`, `blink_creds.json`) and generated data (`videoclips`, `found_cameras.py`).
