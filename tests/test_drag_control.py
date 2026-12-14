"""Tests for the safety-gated pinch-to-drag mouse controller."""

from __future__ import annotations

import pytest

from walltouch.drag_control import MouseDragController


class FakeMouse:
    def __init__(self) -> None:
        self.events: list[str] = []
        self.fail_down = False
        self.fail_up = False

    def left_button_down(self) -> None:
        self.events.append("down")
        if self.fail_down:
            raise OSError("down failed")

    def left_button_up(self) -> None:
        self.events.append("up")
        if self.fail_up:
            raise OSError("up failed")


def test_stable_pinch_starts_one_hold_and_stable_release_ends_it() -> None:
    backend = FakeMouse()
    controller = MouseDragController(backend)

    controller.update(True, True)
    controller.update(False, True)
    controller.update(False, True)
    assert backend.events == ["down"]
    assert controller.active

    controller.update(False, False)
    assert backend.events == ["down", "up"]
    assert not controller.active


def test_release_on_tracking_loss_and_safety_stop() -> None:
    backend = FakeMouse()
    controller = MouseDragController(backend)
    controller.update(True, True)

    controller.release()

    assert backend.events == ["down", "up"]
    assert not controller.release_pending


def test_failed_release_remains_pending_and_blocks_new_press() -> None:
    backend = FakeMouse()
    controller = MouseDragController(backend)
    controller.update(True, True)
    backend.fail_up = True

    with pytest.raises(OSError, match="up failed"):
        controller.release()
    with pytest.raises(OSError, match="up failed"):
        controller.update(True, True)

    assert backend.events == ["down", "up", "up"]
    assert controller.release_pending

    backend.fail_up = False
    controller.release()
    assert not controller.release_pending


def test_failed_press_still_attempts_release() -> None:
    backend = FakeMouse()
    backend.fail_down = True
    controller = MouseDragController(backend)

    with pytest.raises(OSError, match="down failed"):
        controller.update(True, True)

    assert backend.events == ["down", "up"]
    assert not controller.active


def test_failed_press_and_failed_release_remains_pending() -> None:
    backend = FakeMouse()
    backend.fail_down = True
    backend.fail_up = True
    controller = MouseDragController(backend)

    with pytest.raises(OSError, match="down failed"):
        controller.update(True, True)

    assert backend.events == ["down", "up"]
    assert controller.release_pending

    backend.fail_up = False
    controller.release()
    assert not controller.release_pending


def test_release_is_idempotent_when_no_button_is_owned() -> None:
    backend = FakeMouse()
    controller = MouseDragController(backend)

    controller.release()

    assert backend.events == []
