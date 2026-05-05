from typing import List

from pydantic import BaseModel


class Detection(BaseModel):
    class_id: int
    confidence: float
    bbox: List[float]


class Event(BaseModel):
    camera_id: int
    detections: List[Detection]
    timestamp: float
