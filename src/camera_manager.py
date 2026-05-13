import threading
import time

import httpx

from src.config import BACKEND_URL, POLL_INTERVAL
from src.worker import CameraWorker


class CameraManager:
    def __init__(self):
        self.workers = {}
        # Используем таймаут побольше на случай долгого ответа бэкенда
        self.client = httpx.Client(base_url=BACKEND_URL, timeout=10.0)

    def fetch_cameras(self):
        """Получает список камер напрямую с бэкенда"""
        try:
            response = self.client.get("/cameras/")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            print(f"[MANAGER ERROR] Не удалось обновить список камер: {exc}")
            return []

    def run(self):
        print(f"[MANAGER] Запуск цикла опроса камер (интервал: {POLL_INTERVAL}с)")
        while True:
            cameras = self.fetch_cameras()

            # Собираем актуальные ID из ответа (uuid строки)
            active_ids = {c["id"] for c in cameras}

            # 1. Добавляем новые камеры
            for cam in cameras:
                cam_id = cam["id"]
                if cam_id not in self.workers:
                    # Передаем только нужные поля: id и rtsp_url
                    worker_data = {"id": cam_id, "rtsp_url": cam["rtsp_url"]}
                    worker = CameraWorker(worker_data)
                    thread = threading.Thread(
                        target=worker.run, name=f"Worker-{cam_id}", daemon=True
                    )
                    thread.start()
                    self.workers[cam_id] = worker
                    print(
                        f"[MANAGER] Добавлена новая камера: {cam.get('name', cam_id)}"
                    )

            # 2. Удаляем те, которых больше нет в API
            for cam_id in list(self.workers.keys()):
                if cam_id not in active_ids:
                    print(f"[MANAGER] Удаление камеры: {cam_id}")
                    self.workers[cam_id].stop()
                    del self.workers[cam_id]

            time.sleep(POLL_INTERVAL)
