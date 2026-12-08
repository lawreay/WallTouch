"""Tests for the global emergency-stop keyboard chord."""

from walltouch.hotkeys import (
    KEY_DOWN_MASK,
    VK_CONTROL,
    VK_MENU,
    VK_SPACE,
    GlobalEmergencyStop,
)


class FakeKeyboard:
    def __init__(self) -> None:
        self.down: set[int] = set()

    def key_state(self, key: int) -> int:
        return -KEY_DOWN_MASK if key in self.down else 0

    def press_chord(self) -> None:
        self.down.update((VK_CONTROL, VK_MENU, VK_SPACE))

    def release_all(self) -> None:
        self.down.clear()


def test_emergency_chord_triggers_once_while_held() -> None:
    keyboard = FakeKeyboard()
    stop = GlobalEmergencyStop(keyboard.key_state)

    keyboard.press_chord()
    assert stop.poll() is True
    assert stop.poll() is False
    assert stop.poll() is False


def test_emergency_chord_can_trigger_again_after_release() -> None:
    keyboard = FakeKeyboard()
    stop = GlobalEmergencyStop(keyboard.key_state)

    keyboard.press_chord()
    assert stop.poll() is True
    keyboard.release_all()
    assert stop.poll() is False
    keyboard.press_chord()
    assert stop.poll() is True


def test_partial_chord_does_not_trigger() -> None:
    keyboard = FakeKeyboard()
    stop = GlobalEmergencyStop(keyboard.key_state)

    keyboard.down.update((VK_CONTROL, VK_SPACE))
    assert stop.poll() is False

    keyboard.down.add(VK_MENU)
    assert stop.poll() is True


def test_releasing_one_key_resets_chord_edge() -> None:
    keyboard = FakeKeyboard()
    stop = GlobalEmergencyStop(keyboard.key_state)

    keyboard.press_chord()
    assert stop.poll() is True
    keyboard.down.remove(VK_SPACE)
    assert stop.poll() is False
    keyboard.down.add(VK_SPACE)
    assert stop.poll() is True
