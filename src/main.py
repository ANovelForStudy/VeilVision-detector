import sys
import threading
from pathlib import Path

import uvicorn

sys.path.append(str(Path(__file__).parents[1]))

from fastapi import FastAPI

from src.camera_manager import CameraManager


async def lifespan(app: FastAPI):
    thread = threading.Thread(
        target=manager.run,
        daemon=True,
    )
    thread.start()

    yield


app = FastAPI(
    lifespan=lifespan,
)
manager = CameraManager()


@app.get("/health")
def health():
    return {
        "status": "ok",
    }


if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8001,
        reload=False,
    )
