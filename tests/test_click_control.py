"""Tests for exception-safe left mouse click handling."""

import pytest

from walltouch.pointer_control import MouseClickController


class FakeMouse:
    def __init__(self) -> None:
        self.events: list[str] = []
        self.fail_down = False
        self.fail_up = False

    def left_button_down(self) -> None:
        self.events.append("down")
        if self.fail_down:
            raise OSError("press failed")

    def left_button_up(self) -> None:
        self.events.append("up")
        if self.fail_up:
            raise OSError("release failed")


def test_click_presses_and_releases_exactly_once() -> None:
    backend = FakeMouse()
    controller = MouseClickController(backend)

    controller.click()

    assert backend.events == ["down", "up"]
    assert controller.button_may_be_down is False


def test_press_failure_still_attempts_release() -> None:
    backend = FakeMouse()
    backend.fail_down = True
    controller = MouseClickController(backend)

    with pytest.raises(OSError, match="press failed"):
        controller.click()

    assert backend.events == ["down", "up"]
    assert controller.button_may_be_down is False


def test_failed_release_remains_pending_and_can_be_retried() -> None:
    backend = FakeMouse()
    backend.fail_up = True
    controller = MouseClickController(backend)

    with pytest.raises(OSError, match="release failed"):
        controller.click()

    assert controller.button_may_be_down is True
    backend.fail_up = False
    controller.release()

    assert backend.events == ["down", "up", "up"]
    assert controller.button_may_be_down is False


def test_release_is_noop_when_controller_did_not_press() -> None:
    backend = FakeMouse()
    controller = MouseClickController(backend)

    controller.release()

    assert backend.events == []
