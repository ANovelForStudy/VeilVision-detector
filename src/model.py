from ultralytics import YOLO

from src.config import MODEL_PATH

model = YOLO(MODEL_PATH)


def detect(frame):
    results = model(frame, device="cpu", verbose=False)

    detections = []
    annotated_frame = frame.copy()

    for r in results:
        annotated_frame = r.plot()

        for box in r.boxes:
            detections.append(
                {
                    "class_id": int(box.cls[0]),
                    "confidence": float(box.conf[0]),
                    "bbox": box.xyxy[0].tolist(),
                }
            )

    return detections, annotated_frame
