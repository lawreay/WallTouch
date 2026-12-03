"""Tests for the Windows mouse input adapter without requiring Windows."""

import ctypes

import pytest

from walltouch import pointer


class FakeUser32:
    def __init__(self, accepted_events: int = 1) -> None:
        self.accepted_events = accepted_events
        self.flags: list[int] = []

    def SendInput(self, count: int, event_pointer: object, event_size: int) -> int:
        assert count == 1
        assert event_size == ctypes.sizeof(pointer._Input)
        event = ctypes.cast(
            event_pointer,
            ctypes.POINTER(pointer._Input),
        ).contents
        self.flags.append(int(event.mouse.flags))
        return self.accepted_events


def make_pointer(user32: FakeUser32) -> pointer.WindowsPointer:
    instance = pointer.WindowsPointer.__new__(pointer.WindowsPointer)
    instance._user32 = user32
    return instance


def test_left_button_methods_send_expected_flags() -> None:
    user32 = FakeUser32()
    backend = make_pointer(user32)

    backend.left_button_down()
    backend.left_button_up()

    assert user32.flags == [
        pointer.WindowsPointer.MOUSEEVENTF_LEFTDOWN,
        pointer.WindowsPointer.MOUSEEVENTF_LEFTUP,
    ]


def test_rejected_mouse_event_raises_pointer_error(monkeypatch: pytest.MonkeyPatch) -> None:
    user32 = FakeUser32(accepted_events=0)
    backend = make_pointer(user32)
    monkeypatch.setattr(pointer.ctypes, "get_last_error", lambda: 5, raising=False)

    with pytest.raises(pointer.PointerError, match="did not accept"):
        backend.left_button_down()


def test_send_input_acceptance_of_partial_count_is_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user32 = FakeUser32(accepted_events=2)
    backend = make_pointer(user32)
    monkeypatch.setattr(pointer.ctypes, "get_last_error", lambda: 87, raising=False)

    with pytest.raises(pointer.PointerError, match="did not accept"):
        backend.left_button_up()
