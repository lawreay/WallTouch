"""MediaPipe Tasks hand landmark detection."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

INDEX_FINGER_TIP = 8


@dataclass(frozen=True)
class FingerPoint:
    """Normalized index fingertip coordinates returned by MediaPipe."""

    x: float
    y: float
    z: float


def extract_index_fingertip(result: object) -> FingerPoint | None:
    """Extract the first detected hand's index fingertip from a task result."""
    hands = getattr(result, "hand_landmarks", None)
    if not hands:
        return None

    landmarks = hands[0]
    if len(landmarks) <= INDEX_FINGER_TIP:
        return None

    point = landmarks[INDEX_FINGER_TIP]
    return FingerPoint(x=float(point.x), y=float(point.y), z=float(point.z))


class HandTracker:
    """Runs the MediaPipe Hand Landmarker in video mode."""

    def __init__(self, model_path: Path) -> None:
        if not model_path.is_file():
            raise FileNotFoundError(
                f"Hand Landmarker model not found: {model_path}\n"
                "Run .\\scripts\\download_model.ps1 from the repository root."
            )

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(model_path)),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._landmarker = mp.tasks.vision.HandLandmarker.create_from_options(options)

    def detect(self, frame_bgr: np.ndarray, timestamp_ms: int) -> FingerPoint | None:
        """Detect a hand in a BGR camera frame and return its index fingertip."""
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        result = self._landmarker.detect_for_video(mp_image, timestamp_ms)
        return extract_index_fingertip(result)

    def close(self) -> None:
        """Release MediaPipe resources."""
        self._landmarker.close()
