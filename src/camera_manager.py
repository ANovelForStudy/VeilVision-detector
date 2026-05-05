import threading
import time

from src.config import POLL_INTERVAL
from src.worker import CameraWorker


class CameraManager:
    def __init__(self):
        self.workers = {}

    def fetch_cameras(self):
        return [
            {"id": 1, "rtsp_url": "rtsp://localhost:8554/stream"},
        ]

    def run(self):
        while True:
            cameras = self.fetch_cameras()
            camera_ids = {c["id"] for c in cameras}

            # Start new added cameras
            for cam in cameras:
                if cam["id"] not in self.workers:
                    worker = CameraWorker(cam)
                    thread = threading.Thread(target=worker.run, daemon=True)
                    thread.start()
                    self.workers[cam["id"]] = worker

            # Stop removed cameras
            for cam_id in list(self.workers.keys()):
                if cam_id not in camera_ids:
                    self.workers[cam_id].stop()
                    del self.workers[cam_id]

            time.sleep(POLL_INTERVAL)
