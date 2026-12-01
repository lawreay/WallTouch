"""OpenCV webcam capture with explicit lifecycle and errors."""

from __future__ import annotations

import cv2
import numpy as np


class CameraError(RuntimeError):
    """Raised when the webcam cannot be opened or read."""


class Camera:
    """Small wrapper around an OpenCV video capture device."""

    def __init__(self, device_index: int = 0, width: int = 1280, height: int = 720) -> None:
        self.device_index = device_index
        self.width = width
        self.height = height
        self._capture: cv2.VideoCapture | None = None

    def open(self) -> None:
        """Open the configured webcam and request a preferred frame size."""
        if self._capture is not None:
            return

        capture = cv2.VideoCapture(self.device_index)
        if not capture.isOpened():
            capture.release()
            raise CameraError(
                f"Could not open camera {self.device_index}. "
                "Check that it is connected, not in use by another app, "
                "and try another --camera-index."
            )

        capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self._capture = capture

    def read(self) -> np.ndarray:
        """Return the next BGR frame or raise a useful camera error."""
        if self._capture is None:
            raise CameraError("Camera has not been opened.")

        success, frame = self._capture.read()
        if not success or frame is None:
            raise CameraError(f"Camera {self.device_index} stopped returning frames.")

        return frame

    def release(self) -> None:
        """Release the camera if it was opened."""
        if self._capture is not None:
            self._capture.release()
            self._capture = None
