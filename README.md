# Blinkpy Scripts & Extensions

This is a fork of [blinkpy](https://github.com/fronzbot/blinkpy) enhanced with additional scripts for camera management, historical data analysis, and live view streaming.

## Features added in this fork

- **Fix Login**: Patched logic to handle "App Update Required" and 2FA flows correctly.
- **Live View**: View real-time camera streams using a local proxy (`live_view.py`).
- **Historical Analysis**: Discover old or renamed cameras by scanning video history (`get_camera_names.py`).
- **Smart Downloading**: Script to mass-download videos from specific or all cameras (`save.py`).

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install python-dotenv
   ```

2. **Setup Credentials**
   Create a `.env` file in the root directory:
   ```ini
   BLINK_USERNAME=your_email@example.com
   BLINK_PASSWORD=your_password
   ```

3. **Login**
   Run the login script to authenticate and handle 2FA (if needed). Credentials will be cached in `blink_creds.json`.
   ```bash
   python login.py
   ```

## Usage

### 🎥 Live View
Watch a camera stream in real-time. This starts a local proxy that you can connect to with VLC/MPV.
```bash
python live_view.py "Camera Name" --port 8080
```

### 🔍 Discovery
Find all cameras that have ever recorded a video in the last 60 days, even if they are renamed or removed.
```bash
python get_camera_names.py
```
*Outputs distinct camera lists to `found_cameras.py`.*

### 💾 Download
Download video clips.
```bash
python save.py
```

## Documentation

For more detailed instructions, see the [User Manual](doc/user_manual.md).
