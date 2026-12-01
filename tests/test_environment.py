"""Smoke tests for the installed computer-vision runtime."""

import cv2
import mediapipe as mp
import numpy as np


def test_runtime_dependencies_import() -> None:
    """Ensure the three core runtime packages can be imported."""
    assert cv2.__version__
    assert mp.__version__
    assert np.__version__


def test_opencv_can_create_a_frame() -> None:
    """Ensure OpenCV and NumPy can exchange a basic image array."""
    frame = np.zeros((32, 32, 3), dtype=np.uint8)

    assert frame.shape == (32, 32, 3)
    assert cv2.cvtColor(frame, cv2.COLOR_BGR2RGB).shape == (32, 32, 3)


def test_mediapipe_tasks_api_is_available() -> None:
    """Ensure the maintained MediaPipe Tasks API is present."""
    assert hasattr(mp, "tasks")
