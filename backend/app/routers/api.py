from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
import time

router = APIRouter()


def get_detector(request: Request):
    return getattr(request.app.state, "detector", None)


@router.get("/status")
def status(request: Request):
    detector = get_detector(request)
    if not detector:
        return {"running": False, "error": "No video source configured"}
    return detector.get_status()


@router.get("/events")
def events(request: Request, limit: int = 50):
    detector = get_detector(request)
    if not detector:
        return []
    return detector.get_events(limit)


@router.get("/snapshot")
def snapshot(request: Request):
    detector = get_detector(request)
    if not detector:
        return {"error": "No video source configured"}
    frame = detector.get_frame_bytes()
    if not frame:
        return {"error": "No frame available"}
    return StreamingResponse(
        iter([frame]),
        media_type="image/jpeg",
        headers={"Cache-Control": "no-cache"},
    )


@router.get("/feed")
def live_feed(request: Request):
    detector = get_detector(request)
    if not detector:
        return {"error": "No video source configured"}

    def generate():
        while True:
            frame = detector.get_frame_bytes()
            if frame:
                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n"
                )
            time.sleep(0.05)

    return StreamingResponse(
        generate(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )


@router.post("/start")
def start_detector(request: Request):
    detector = get_detector(request)
    if not detector:
        return {"error": "No video source configured"}
    detector.start()
    return {"status": "started"}


@router.post("/stop")
def stop_detector(request: Request):
    detector = get_detector(request)
    if not detector:
        return {"error": "No video source configured"}
    detector.stop()
    return {"status": "stopped"}
