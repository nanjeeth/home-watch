"""
Generate a sample test video with moving shapes for testing motion detection.
Run this to create samples/test.mp4, then start the server with TEST_VIDEO=./samples/test.mp4
"""
import cv2
import numpy as np
from pathlib import Path
import math

SAMPLES_DIR = Path("./samples")
SAMPLES_DIR.mkdir(exist_ok=True)

WIDTH, HEIGHT = 640, 480
FPS = 20
DURATION = 30
TOTAL_FRAMES = FPS * DURATION

out_path = str(SAMPLES_DIR / "test.mp4")
fourcc = cv2.VideoWriter_fourcc(*"mp4v")
writer = cv2.VideoWriter(out_path, fourcc, FPS, (WIDTH, HEIGHT))

print(f"Generating {DURATION}s test video at {FPS} fps...")

for i in range(TOTAL_FRAMES):
    frame = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    frame[:] = (30, 30, 30)

    # Static background elements
    cv2.rectangle(frame, (50, 350), (200, 480), (60, 60, 60), -1)
    cv2.rectangle(frame, (400, 300), (600, 480), (50, 70, 50), -1)

    t = i / FPS

    # Moving circle (person-like) — appears at t=5s, crosses screen
    if 5 <= t <= 15:
        progress = (t - 5) / 10
        cx = int(progress * WIDTH)
        cy = 300
        cv2.circle(frame, (cx, cy), 30, (0, 0, 200), -1)
        cv2.circle(frame, (cx, cy - 45), 20, (0, 0, 200), -1)

    # Second motion event at t=20s
    if 20 <= t <= 28:
        progress = (t - 20) / 8
        cx = int((1 - progress) * WIDTH)
        cy = 250 + int(50 * math.sin(progress * math.pi * 4))
        cv2.rectangle(frame, (cx - 25, cy - 25), (cx + 25, cy + 25), (200, 100, 0), -1)

    writer.write(frame)

writer.release()
print(f"Test video saved to {out_path}")
print(f"\nTo test, run:")
print(f"  set TEST_VIDEO=./samples/test.mp4")
print(f"  python run.py")
