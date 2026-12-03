"""MediaPipe Tasks hand landmark detection."""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isfinite
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

THUMB_TIP = 4
INDEX_FINGER_TIP = 8
WRIST = 0
MIDDLE_FINGER_MCP = 9
MIN_HAND_SCALE = 1e-6


@dataclass(frozen=True)
class FingerPoint:
    """Normalized fingertip coordinates returned by MediaPipe."""

    x: float
    y: float
    z: float


@dataclass(frozen=True)
class HandObservation:
    """Minimal immutable hand data for pointer movement and pinch recognition."""

    thumb_tip: FingerPoint
    index_tip: FingerPoint
    hand_scale: float
    normalized_pinch_distance: float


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


def extract_hand_observation(result: object) -> HandObservation | None:
    """Extract fingertip landmarks and a hand-relative pinch measurement."""
    hands = getattr(result, "hand_landmarks", None)
    if not hands:
        return None

    landmarks = hands[0]
    required_index = max(THUMB_TIP, INDEX_FINGER_TIP, WRIST, MIDDLE_FINGER_MCP)
    if len(landmarks) <= required_index:
        return None

    thumb = landmarks[THUMB_TIP]
    index = landmarks[INDEX_FINGER_TIP]
    wrist = landmarks[WRIST]
    middle_mcp = landmarks[MIDDLE_FINGER_MCP]

    hand_scale = hypot(
        float(middle_mcp.x) - float(wrist.x),
        float(middle_mcp.y) - float(wrist.y),
    )
    if not isfinite(hand_scale) or hand_scale <= MIN_HAND_SCALE:
        return None

    pinch_distance = hypot(float(index.x) - float(thumb.x), float(index.y) - float(thumb.y))
    normalized_distance = pinch_distance / hand_scale
    if not isfinite(normalized_distance):
        return None

    return HandObservation(
        thumb_tip=FingerPoint(float(thumb.x), float(thumb.y), float(thumb.z)),
        index_tip=FingerPoint(float(index.x), float(index.y), float(index.z)),
        hand_scale=hand_scale,
        normalized_pinch_distance=normalized_distance,
    )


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

    def _detect_result(self, frame_bgr: np.ndarray, timestamp_ms: int) -> object:
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        return self._landmarker.detect_for_video(mp_image, timestamp_ms)

    def detect_hand(self, frame_bgr: np.ndarray, timestamp_ms: int) -> HandObservation | None:
        """Detect one hand and return its fingertip and pinch measurements."""
        return extract_hand_observation(self._detect_result(frame_bgr, timestamp_ms))

    def detect(self, frame_bgr: np.ndarray, timestamp_ms: int) -> FingerPoint | None:
        """Detect a hand and return its index fingertip for pointer tracking."""
        return extract_index_fingertip(self._detect_result(frame_bgr, timestamp_ms))

    def close(self) -> None:
        """Release MediaPipe resources."""
        self._landmarker.close()
