import os
from pathlib import Path

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000/api")

POLL_INTERVAL = 30  # seconds
FRAME_SKIP = 25  # process every Nth frame
EVENT_COOLDOWN = 5  # seconds between events

MODEL_PATH = Path("models") / "nano.pt"
