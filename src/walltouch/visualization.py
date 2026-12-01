"""OpenCV diagnostic preview rendering."""

from __future__ import annotations

import cv2
import numpy as np

from walltouch.tracking import FingerPoint


def draw_preview(
    frame: np.ndarray,
    fingertip: FingerPoint | None,
    fps: float,
) -> np.ndarray:
    """Draw hand tracking status and fingertip marker on a frame."""
    preview = frame.copy()
    height, width = preview.shape[:2]

    if fingertip is None:
        status = "NO HAND DETECTED"
        status_color = (0, 165, 255)
    else:
        pixel_x = min(max(int(fingertip.x * width), 0), width - 1)
        pixel_y = min(max(int(fingertip.y * height), 0), height - 1)
        cv2.circle(preview, (pixel_x, pixel_y), 12, (0, 220, 80), 2)
        cv2.circle(preview, (pixel_x, pixel_y), 4, (0, 220, 80), -1)
        status = f"INDEX TIP  X: {fingertip.x:.3f}  Y: {fingertip.y:.3f}"
        status_color = (0, 220, 80)

    cv2.rectangle(preview, (0, 0), (width, 76), (25, 25, 25), -1)
    cv2.putText(
        preview, status, (18, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.62,
        status_color, 2, cv2.LINE_AA,
    )
    cv2.putText(
        preview, f"FPS: {fps:.1f}  |  Press Q or ESC to quit",
        (18, 58), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (235, 235, 235), 1, cv2.LINE_AA,
    )
    return preview
