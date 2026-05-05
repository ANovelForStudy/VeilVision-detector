from pathlib import Path

# BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

POLL_INTERVAL = 10  # seconds
FRAME_SKIP = 10  # process every Nth frame
EVENT_COOLDOWN = 5  # seconds between events

MODEL_PATH = Path("models") / "nano.pt"
