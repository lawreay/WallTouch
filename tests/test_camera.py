"""Tests for webcam lifecycle error handling."""

import pytest

from walltouch.camera import Camera, CameraError


class FakeCapture:
    def __init__(self, opened: bool) -> None:
        self.opened = opened
        self.released = False

    def isOpened(self) -> bool:
        return self.opened

    def release(self) -> None:
        self.released = True

    def set(self, _property: int, _value: int) -> None:
        return None


def test_camera_reports_unavailable_device(monkeypatch: pytest.MonkeyPatch) -> None:
    capture = FakeCapture(opened=False)
    monkeypatch.setattr("walltouch.camera.cv2.VideoCapture", lambda _index: capture)
    camera = Camera(device_index=9)

    with pytest.raises(CameraError, match="Could not open camera 9"):
        camera.open()

    assert capture.released


def test_camera_read_requires_open_device() -> None:
    camera = Camera()

    with pytest.raises(CameraError, match="has not been opened"):
        camera.read()
