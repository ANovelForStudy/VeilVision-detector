from uuid import UUID

from pydantic import BaseModel


class Event(BaseModel):
    event_type: str
    confidence: float
    image_path: str | None = None
    camera_id: UUID

    # detections: list[Detection] # bbox
    # timestamp: float
