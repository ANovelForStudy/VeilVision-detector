import time
from datetime import datetime
from pathlib import Path

import cv2

from src.config import EVENT_COOLDOWN, FRAME_SKIP
from src.model import detect


class CameraWorker:
    def __init__(self, camera):
        self.camera = camera
        self.running = True
        self.last_event_time = 0

        self.output_dir = Path(f"runs/detections/cam_{self.camera['id']}")
        self.output_dir.mkdir(exist_ok=True)

    def run(self):
        print(f"[WORKER] Start camera {self.camera['id']}")

        cap = cv2.VideoCapture(self.camera["rtsp_url"], cv2.CAP_FFMPEG)
        frame_count = 0

        while self.running:
            ret, frame = cap.read()

            if not ret:
                print(f"[WORKER] Reconnect camera {self.camera['id']}")
                cap.release()
                time.sleep(2)
                cap = cv2.VideoCapture(self.camera["rtsp_url"], cv2.CAP_FFMPEG)
                continue

            frame_count += 1

            if frame_count % FRAME_SKIP != 0:
                continue

            detections, annotated_frame = detect(frame)

            if detections:
                now = time.time()

                self.save_frame(annotated_frame)

                if now - self.last_event_time > EVENT_COOLDOWN:
                    self.last_event_time = now
                    self.send_event(detections)

        cap.release()

    def save_frame(self, frame):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"{self.output_dir}/{timestamp}.jpg"

        cv2.imwrite(filename, frame)

    def send_event(self, detections):
        payload = {
            "camera_id": self.camera["id"],
            "detections": detections,
            "timestamp": time.time(),
        }

        print(f"[EVENT] {payload}")

    def stop(self):
        self.running = False
