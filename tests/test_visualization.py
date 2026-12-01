"""Tests for the OpenCV preview renderer."""

import numpy as np

from walltouch.tracking import FingerPoint
from walltouch.visualization import draw_preview


def test_preview_keeps_frame_dimensions_without_hand() -> None:
    frame = np.zeros((120, 160, 3), dtype=np.uint8)

    preview = draw_preview(frame, None, 25.0)

    assert preview.shape == frame.shape
    assert not np.shares_memory(preview, frame)


def test_preview_renders_detected_fingertip() -> None:
    frame = np.zeros((120, 160, 3), dtype=np.uint8)

    preview = draw_preview(frame, FingerPoint(0.5, 0.5, 0.0), 25.0)

    assert preview.shape == frame.shape
    assert np.any(preview != frame)
