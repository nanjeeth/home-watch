import cv2
import time
import threading
import logging
from datetime import datetime
from pathlib import Path
from app.config import (
    MOTION_THRESHOLD,
    MOTION_MIN_AREA,
    CLIP_DURATION_SECONDS,
    COOLDOWN_SECONDS,
    CLIPS_DIR,
    SNAPSHOTS_DIR,
)

logger = logging.getLogger(__name__)


class MotionDetector:
    def __init__(self, source: str):
        self.source = source
        self.running = False
        self.thread = None
        self.events: list[dict] = []
        self.last_motion_time = 0.0
        self.current_frame = None
        self.motion_detected = False
        self.lock = threading.Lock()

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        logger.info("Motion detector started on %s", self.source)

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("Motion detector stopped")

    def _open_capture(self) -> cv2.VideoCapture:
        source = self.source
        if source.isdigit():
            source = int(source)
        cap = cv2.VideoCapture(source)
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open video source: {self.source}")
        return cap

    def _run(self):
        cap = self._open_capture()
        fps = cap.get(cv2.CAP_PROP_FPS) or 20
        frame_delay = 1.0 / fps

        bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=500, varThreshold=MOTION_THRESHOLD, detectShadows=True
        )

        recording = False
        writer = None
        record_start = 0.0
        clip_path = None
        snapshot_path = None

        try:
            while self.running:
                ret, frame = cap.read()
                if not ret:
                    if isinstance(self.source, str) and not self.source.startswith("rtsp"):
                        logger.info("End of video file, stopping")
                        break
                    time.sleep(0.5)
                    cap.release()
                    cap = self._open_capture()
                    continue

                display = cv2.resize(frame, (640, 480))

                with self.lock:
                    self.current_frame = display.copy()

                fg_mask = bg_subtractor.apply(display)
                _, thresh = cv2.threshold(fg_mask, 200, 255, cv2.THRESH_BINARY)

                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
                thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
                thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)

                contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                motion_areas = [c for c in contours if cv2.contourArea(c) > MOTION_MIN_AREA]
                motion_now = len(motion_areas) > 0

                with self.lock:
                    self.motion_detected = motion_now

                now = time.time()

                if motion_now and not recording:
                    if now - self.last_motion_time > COOLDOWN_SECONDS:
                        recording = True
                        record_start = now
                        self.last_motion_time = now

                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        clip_path = str(CLIPS_DIR / f"motion_{timestamp}.mp4")
                        snapshot_path = str(SNAPSHOTS_DIR / f"motion_{timestamp}.jpg")

                        h, w = display.shape[:2]
                        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                        writer = cv2.VideoWriter(clip_path, fourcc, fps, (w, h))

                        cv2.imwrite(snapshot_path, display)
                        logger.info("Motion detected — recording %s", clip_path)

                if recording:
                    writer.write(display)
                    if now - record_start >= CLIP_DURATION_SECONDS:
                        writer.release()
                        writer = None
                        recording = False

                        event = {
                            "timestamp": datetime.now().isoformat(),
                            "clip": clip_path,
                            "snapshot": snapshot_path,
                            "duration": CLIP_DURATION_SECONDS,
                        }
                        with self.lock:
                            self.events.append(event)

                        logger.info("Clip saved: %s", clip_path)

                time.sleep(frame_delay)

        finally:
            if writer:
                writer.release()
            cap.release()

    def get_status(self) -> dict:
        with self.lock:
            return {
                "running": self.running,
                "motion_detected": self.motion_detected,
                "total_events": len(self.events),
                "source": self.source,
            }

    def get_events(self, limit: int = 50) -> list[dict]:
        with self.lock:
            return list(reversed(self.events[-limit:]))

    def get_frame_bytes(self) -> bytes | None:
        with self.lock:
            if self.current_frame is None:
                return None
            _, buf = cv2.imencode(".jpg", self.current_frame)
            return buf.tobytes()
