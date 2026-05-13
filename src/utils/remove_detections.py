import shutil
from pathlib import Path

DETECTIONS_PATH = Path(__file__).parents[2] / "runs" / "detections"

CAMERA_FOLDERS = list(DETECTIONS_PATH.glob("*"))

for folder in CAMERA_FOLDERS:
    if "cam" in str(folder):
        shutil.rmtree(folder)
