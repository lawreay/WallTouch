"""OpenCV diagnostic and calibration preview rendering."""

from __future__ import annotations

from collections.abc import Sequence

import cv2
import numpy as np

from walltouch.calibration import Point2D
from walltouch.tracking import FingerPoint

PREVIEW_HEADER_HEIGHT = 96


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
    """Draw tracking status, calibration selections, and mapped output preview."""
    frame_height, frame_width = frame.shape[:2]
    preview = np.zeros(
        (frame_height + PREVIEW_HEADER_HEIGHT, frame_width, 3),
        dtype=frame.dtype,
    )
    preview[PREVIEW_HEADER_HEIGHT:, :] = frame

    if fingertip is None:
        status = "NO HAND DETECTED"
        status_color = (0, 165, 255)
    else:
        pixel_x = min(max(int(fingertip.x * frame_width), 0), frame_width - 1)
        pixel_y = min(max(int(fingertip.y * frame_height), 0), frame_height - 1)
        cv2.circle(
            preview,
            (pixel_x, pixel_y + PREVIEW_HEADER_HEIGHT),
            12,
            (0, 220, 80),
            2,
        )
        cv2.circle(
            preview,
            (pixel_x, pixel_y + PREVIEW_HEADER_HEIGHT),
            4,
            (0, 220, 80),
            -1,
        )
        status = f"INDEX TIP  X: {fingertip.x:.3f}  Y: {fingertip.y:.3f}"
        status_color = (0, 220, 80)

    cv2.rectangle(
        preview,
        (0, 0),
        (frame_width - 1, PREVIEW_HEADER_HEIGHT - 1),
        (25, 25, 25),
        -1,
    )
    cv2.putText(
        preview,
        status,
        (18, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.62,
        status_color,
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        preview,
        "V: accuracy  P: pointer  G: clicks  SPACE: stop  Q: quit",
        (18, 55),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (235, 235, 235),
        1,
        cv2.LINE_AA,
    )
    performance_label = performance_status or f"FPS: {fps:.1f}"
    if performance_label:
        cv2.putText(
            preview,
            performance_label[:110],
            (18, 82),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (190, 210, 230),
            1,
            cv2.LINE_AA,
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
            cv2.circle(preview, tuple(point), 9, (0, 200, 255), 2)
            cv2.putText(
                preview,
                str(index + 1),
                (int(point[0]) + 10, int(point[1]) - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 200, 255),
                2,
                cv2.LINE_AA,
            )
        if len(points) > 1:
            cv2.polylines(
                preview,
                [points.reshape((-1, 1, 2))],
                isClosed=len(points) == 4,
                color=(0, 200, 255),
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
        cv2.putText(
            preview,
            "PLACE FINGERTIP HERE",
            (text_x, text_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (0, 215, 255),
            2,
            cv2.LINE_AA,
        )

    if calibration_status:
        cv2.putText(
            preview,
            calibration_status[:110],
            (18, frame_height + PREVIEW_HEADER_HEIGHT - 42),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )

    if pointer_status:
        pointer_color = (
            (0, 220, 80)
            if pointer_status.startswith("POINTER ACTIVE")
            else (180, 180, 180)
        )
        cv2.putText(
            preview,
            pointer_status,
            (18, frame_height + PREVIEW_HEADER_HEIGHT - 16),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            pointer_color,
            1,
            cv2.LINE_AA,
        )

    if mapped_point is not None and output_size is not None:
        output_width, output_height = output_size
        panel_width, panel_height = 220, 140
        panel_x = max(10, frame_width - panel_width - 16)
        panel_y = PREVIEW_HEADER_HEIGHT + 16
        cv2.rectangle(
            preview,
            (panel_x, panel_y),
            (panel_x + panel_width, panel_y + panel_height),
            (35, 35, 35),
            -1,
        )
        cv2.rectangle(
            preview,
            (panel_x, panel_y),
            (panel_x + panel_width, panel_y + panel_height),
            (230, 230, 230),
            1,
        )
        cv2.putText(
            preview,
            f"Mapped: {mapped_point[0]:.0f}, {mapped_point[1]:.0f}",
            (panel_x + 8, panel_y + 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.42,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )
        left, top = panel_x + 8, panel_y + 30
        right, bottom = panel_x + panel_width - 8, panel_y + panel_height - 8
        cv2.rectangle(preview, (left, top), (right, bottom), (100, 100, 100), 1)
        marker_x = left + round(mapped_point[0] / max(output_width - 1, 1) * (right - left))
        marker_y = top + round(mapped_point[1] / max(output_height - 1, 1) * (bottom - top))
        marker_x = min(max(marker_x, left), right)
        marker_y = min(max(marker_y, top), bottom)
        cv2.circle(preview, (marker_x, marker_y), 5, (0, 220, 80), -1)

    return preview
