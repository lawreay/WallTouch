"""OpenCV preview rendering for tracking, calibration, and interaction status."""

from __future__ import annotations

from collections.abc import Sequence

import cv2
import numpy as np

from walltouch.calibration import Point2D
from walltouch.tracking import FingerPoint

PREVIEW_HEADER_HEIGHT = 132

_BACKGROUND = (25, 25, 25)
_PANEL = (38, 38, 38)
_TEXT = (225, 225, 225)
_MUTED = (155, 165, 175)
_GREEN = (70, 210, 110)
_AMBER = (0, 190, 255)
_RED = (70, 70, 235)


def _put_text(
    image: np.ndarray,
    text: str,
    position: tuple[int, int],
    color: tuple[int, int, int] = _TEXT,
    scale: float = 0.46,
    thickness: int = 1,
) -> None:
    """Draw a consistently styled line of preview text."""
    cv2.putText(
        image,
        text,
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        color,
        thickness,
        cv2.LINE_AA,
    )


def _pointer_status_color(status: str) -> tuple[int, int, int]:
    """Choose a clear text color for the current pointer/input state."""
    if status.startswith(("POINTER ACTIVE", "CLICKS ARMED")):
        return _GREEN
    if status.startswith("POINTER ARMED"):
        return _AMBER
    if status.startswith("POINTER OFF"):
        return _RED
    return _MUTED


def _calibration_status_color(status: str) -> tuple[int, int, int]:
    """Distinguish completed calibration from active guidance and errors."""
    if status.startswith(("CALIBRATED", "ACCURACY DONE")):
        return _GREEN
    if status.startswith(("CALIBRATION:", "ACCURACY")):
        return _AMBER
    if status.startswith(("CALIBRATION ERROR", "ACCURACY ERROR")):
        return _RED
    return _MUTED


def draw_preview(
    frame: np.ndarray,
    fingertip: FingerPoint | None,
    fps: float,
    calibration_corners: Sequence[Point2D] = (),
    calibration_status: str | None = None,
    pointer_status: str | None = None,
    mapped_point: Point2D | None = None,
    output_size: tuple[int, int] | None = None,
    performance_status: str | None = None,
    accuracy_target_camera: Point2D | None = None,
) -> np.ndarray:
    """Draw a clear status header, camera view, and mapped-output diagnostic."""
    frame_height, frame_width = frame.shape[:2]
    preview = np.zeros(
        (frame_height + PREVIEW_HEADER_HEIGHT, frame_width, 3),
        dtype=frame.dtype,
    )
    preview[:PREVIEW_HEADER_HEIGHT] = _BACKGROUND
    preview[PREVIEW_HEADER_HEIGHT:] = frame

    if fingertip is None:
        tracking_status = "NO HAND DETECTED"
        tracking_color = _AMBER
    else:
        pixel_x = min(max(int(fingertip.x * frame_width), 0), frame_width - 1)
        pixel_y = min(max(int(fingertip.y * frame_height), 0), frame_height - 1)
        cv2.circle(
            preview,
            (pixel_x, pixel_y + PREVIEW_HEADER_HEIGHT),
            12,
            _GREEN,
            2,
        )
        cv2.circle(
            preview,
            (pixel_x, pixel_y + PREVIEW_HEADER_HEIGHT),
            4,
            _GREEN,
            -1,
        )
        tracking_status = f"HAND TRACKED   X {fingertip.x:.3f}   Y {fingertip.y:.3f}"
        tracking_color = _GREEN

    _put_text(preview, "WALLTOUCH", (18, 25), _TEXT, 0.58, 2)
    _put_text(preview, "LIVE CAMERA", (150, 25), _MUTED, 0.40)

    performance_label = performance_status or f"FPS: {fps:.1f}"
    metrics_x = max(18, frame_width - 230)
    _put_text(preview, performance_label[:38], (metrics_x, 25), _MUTED, 0.40)

    _put_text(preview, tracking_status, (18, 51), tracking_color, 0.48, 1)

    if pointer_status:
        _put_text(
            preview,
            pointer_status[:105],
            (18, 77),
            _pointer_status_color(pointer_status),
            0.43,
        )

    if calibration_status:
        _put_text(
            preview,
            calibration_status[:105],
            (18, 101),
            _calibration_status_color(calibration_status),
            0.42,
        )

    _put_text(
        preview,
        (
            "C CALIBRATE   P POINTER   G CLICKS   V ACCURACY   "
            "H PALM BRAKE   I INFO   SPACE STOP   Q QUIT"
        ),
        (18, 124),
        _MUTED,
        0.37,
    )

    if calibration_corners:
        points = np.asarray(
            [
                (round(x), round(y + PREVIEW_HEADER_HEIGHT))
                for x, y in calibration_corners
            ],
            dtype=np.int32,
        )
        for index, point in enumerate(points):
            cv2.circle(preview, tuple(point), 9, _AMBER, 2)
            _put_text(
                preview,
                str(index + 1),
                (int(point[0]) + 10, int(point[1]) - 10),
                _AMBER,
                0.55,
                2,
            )
        if len(points) > 1:
            cv2.polylines(
                preview,
                [points.reshape((-1, 1, 2))],
                isClosed=len(points) == 4,
                color=_AMBER,
                thickness=2,
            )

    if accuracy_target_camera is not None:
        target_x = round(accuracy_target_camera[0])
        target_y = round(accuracy_target_camera[1] + PREVIEW_HEADER_HEIGHT)
        cv2.circle(preview, (target_x, target_y), 24, (0, 215, 255), 3)
        cv2.circle(preview, (target_x, target_y), 8, (0, 215, 255), 2)
        cv2.line(preview, (target_x - 34, target_y), (target_x + 34, target_y), (0, 215, 255), 2)
        cv2.line(preview, (target_x, target_y - 34), (target_x, target_y + 34), (0, 215, 255), 2)
        text_x = max(12, min(target_x - 90, frame_width - 190))
        text_y = max(PREVIEW_HEADER_HEIGHT + 22, target_y - 34)
        _put_text(preview, "PLACE FINGERTIP HERE", (text_x, text_y), (0, 215, 255), 0.48, 2)

    if mapped_point is not None and output_size is not None:
        output_width, output_height = output_size
        panel_width, panel_height = 220, 140
        panel_x = max(10, frame_width - panel_width - 16)
        panel_y = PREVIEW_HEADER_HEIGHT + 16
        cv2.rectangle(
            preview,
            (panel_x, panel_y),
            (panel_x + panel_width, panel_y + panel_height),
            _PANEL,
            -1,
        )
        cv2.rectangle(
            preview,
            (panel_x, panel_y),
            (panel_x + panel_width, panel_y + panel_height),
            (115, 115, 115),
            1,
        )
        _put_text(
            preview,
            f"MAPPED  {mapped_point[0]:.0f}, {mapped_point[1]:.0f}",
            (panel_x + 8, panel_y + 20),
            _TEXT,
            0.42,
        )
        left, top = panel_x + 8, panel_y + 30
        right, bottom = panel_x + panel_width - 8, panel_y + panel_height - 8
        cv2.rectangle(preview, (left, top), (right, bottom), (100, 100, 100), 1)
        marker_x = left + round(mapped_point[0] / max(output_width - 1, 1) * (right - left))
        marker_y = top + round(mapped_point[1] / max(output_height - 1, 1) * (bottom - top))
        marker_x = min(max(marker_x, left), right)
        marker_y = min(max(marker_y, top), bottom)
        cv2.circle(preview, (marker_x, marker_y), 5, _GREEN, -1)

    return preview
