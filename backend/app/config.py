import os
from pathlib import Path

BASE_DIR = Path(os.getenv("HOME_WATCH_DIR", "./data"))
CLIPS_DIR = BASE_DIR / "clips"
SNAPSHOTS_DIR = BASE_DIR / "snapshots"

CLIPS_DIR.mkdir(parents=True, exist_ok=True)
SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)

RTSP_URL = os.getenv("RTSP_URL", "")
TEST_VIDEO = os.getenv("TEST_VIDEO", "")

MOTION_THRESHOLD = int(os.getenv("MOTION_THRESHOLD", "25"))
MOTION_MIN_AREA = int(os.getenv("MOTION_MIN_AREA", "500"))
CLIP_DURATION_SECONDS = int(os.getenv("CLIP_DURATION", "15"))
COOLDOWN_SECONDS = int(os.getenv("COOLDOWN", "10"))

NOTIFY_ENABLED = os.getenv("NOTIFY_ENABLED", "false").lower() == "true"
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
