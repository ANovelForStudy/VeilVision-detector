import time
from datetime import datetime
from pathlib import Path

import cv2
import httpx

from src.config import BACKEND_URL, EVENT_COOLDOWN, FRAME_SKIP
from src.model import detect


class CameraWorker:
    def __init__(self, camera):
        self.camera = camera
        self.running = True
        self.last_event_time = 0

        self.output_dir = Path(f"runs/detections/cam_{self.camera['id']}")
        self.output_dir.mkdir(exist_ok=True)

        self.client = httpx.Client(
            base_url=BACKEND_URL,
            timeout=10.0,
        )

    def run(self):
        print(f"[WORKER] Start camera {self.camera['id']}")

        cap = cv2.VideoCapture(self.camera["rtsp_url"], cv2.CAP_FFMPEG)
        frame_count = 0

        try:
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

                    if now - self.last_event_time > EVENT_COOLDOWN:
                        img_path = self.save_frame(annotated_frame)

                        max_conf = (
                            max([d.get("confidence", 0) for d in detections])
                            if detections
                            else 0
                        )

                        primary_event_type = detections[0].get("label", "motion")

                        self.last_event_time = now
                        self.send_event(primary_event_type, max_conf, img_path)
        finally:
            cap.release()
            self.client.close()

    def save_frame(self, frame) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        filename = self.output_dir / f"{timestamp}.jpg"
        cv2.imwrite(str(filename), frame)
        return str(filename.absolute())

    def send_event(self, event_type, confidence, image_path):
        payload = {
            "event_type": event_type,
            "confidence": confidence,
            "image_path": None,
            "camera_id": str(self.camera["id"]),
        }

        print(f"[EVENT] {payload}")

        try:
            response = self.client.post("/events/", json=payload)
            response.raise_for_status()
            event_id = response.json()["id"]
            print(
                f"[EVENT SENT] Cam {self.camera['id']}: "
                f"{response.status_code}, id={event_id}"
            )
            self.upload_event_image(event_id, image_path)
        except httpx.HTTPError as exc:
            print(
                f"[EVENT SENDING ERROR] Failed to send event for cam {self.camera['id']}: {exc}"
            )

    def upload_event_image(self, event_id: int, image_path: str):
        path = Path(image_path)
        if not path.is_file():
            print(
                f"[IMAGE UPLOAD ERROR] File not found for event {event_id}: {image_path}"
            )
            return

        try:
            with path.open("rb") as image_file:
                response = self.client.post(
                    f"/events/{event_id}/image",
                    files={"image": (path.name, image_file, "image/jpeg")},
                )
            response.raise_for_status()
            print(
                f"[IMAGE UPLOADED] Event {event_id}, cam {self.camera['id']}: "
                f"{response.status_code}"
            )
        except httpx.HTTPError as exc:
            print(
                f"[IMAGE UPLOAD ERROR] Failed to upload image for event {event_id}, "
                f"cam {self.camera['id']}: {exc}"
            )

    def stop(self):
        self.running = False
