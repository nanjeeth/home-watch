import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.config import RTSP_URL, TEST_VIDEO, CLIPS_DIR, SNAPSHOTS_DIR
from app.detector import MotionDetector
from app.routers import api

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

detector: MotionDetector | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global detector
    source = RTSP_URL or TEST_VIDEO
    if source:
        detector = MotionDetector(source)
        detector.start()
        app.state.detector = detector
    yield
    if detector:
        detector.stop()


app = FastAPI(title="Home Watch", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api.router, prefix="/api")
app.mount("/clips", StaticFiles(directory=str(CLIPS_DIR)), name="clips")
app.mount("/snapshots", StaticFiles(directory=str(SNAPSHOTS_DIR)), name="snapshots")
