"""Tests for the open-palm emergency-stop state machine."""

import pytest

from walltouch.emergency_gesture import OpenPalmEmergencyStop


def test_requires_confirmed_palm_and_one_second_hold() -> None:
    stop = OpenPalmEmergencyStop(hold_seconds=1.0, confirmation_frames=3)

    assert stop.update(True, 0.0) is False
    assert stop.update(True, 0.1) is False
    assert stop.update(True, 0.2) is False
    assert stop.update(True, 0.7) is False
    assert stop.update(True, 1.19) is False
    assert stop.update(True, 1.2) is True
    assert stop.armed is False


def test_triggers_only_once_until_closed_hand_is_seen_stably() -> None:
    stop = OpenPalmEmergencyStop(hold_seconds=0.1, confirmation_frames=1, release_frames=2)

    assert stop.update(True, 0.0) is False
    assert stop.update(True, 0.1) is True
    assert stop.update(True, 0.2) is False
    assert stop.update(False, 0.3) is False
    assert stop.armed is False
    assert stop.update(False, 0.4) is False
    assert stop.armed is True


def test_tracking_loss_cancels_hold_without_rearming_fired_stop() -> None:
    stop = OpenPalmEmergencyStop(hold_seconds=0.1, confirmation_frames=1)

    assert stop.update(True, 0.0) is False
    assert stop.update(None, 0.05) is False
    assert stop.update(True, 0.1) is False
    assert stop.update(True, 0.2) is True
    assert stop.update(None, 0.3) is False
    assert stop.armed is False


def test_closed_hand_interrupts_palm_hold() -> None:
    stop = OpenPalmEmergencyStop(hold_seconds=0.1, confirmation_frames=1)

    assert stop.update(True, 0.0) is False
    assert stop.update(False, 0.05) is False
    assert stop.update(True, 0.1) is False
    assert stop.update(True, 0.2) is True


@pytest.mark.parametrize("hold_seconds", [0.0, -1.0, float("nan"), float("inf")])
def test_rejects_invalid_hold_duration(hold_seconds: float) -> None:
    with pytest.raises(ValueError, match="Hold duration"):
        OpenPalmEmergencyStop(hold_seconds=hold_seconds)


@pytest.mark.parametrize("timestamp", [float("nan"), float("inf")])
def test_rejects_invalid_timestamp(timestamp: float) -> None:
    stop = OpenPalmEmergencyStop()
    with pytest.raises(ValueError, match="Timestamp"):
        stop.update(True, timestamp)


def test_palm_brake_is_enabled_by_default() -> None:
    stop = OpenPalmEmergencyStop()

    assert stop.enabled is True
    assert stop.armed is True


def test_disabled_palm_brake_ignores_open_palm() -> None:
    stop = OpenPalmEmergencyStop(hold_seconds=0.1, confirmation_frames=1)
    stop.set_enabled(False)

    assert stop.enabled is False
    assert stop.update(True, 0.0) is False
    assert stop.update(True, 0.2) is False
    assert stop.armed is False


def test_reenabling_while_palm_is_held_requires_release_and_fresh_hold() -> None:
    stop = OpenPalmEmergencyStop(
        hold_seconds=0.1,
        confirmation_frames=1,
        release_frames=2,
    )
    stop.set_enabled(False)
    stop.set_enabled(True, current_open_palm=True)

    assert stop.enabled is True
    assert stop.armed is False
    assert stop.update(True, 0.0) is False
    assert stop.update(True, 0.2) is False
    assert stop.update(False, 0.3) is False
    assert stop.armed is False
    assert stop.update(False, 0.4) is False
    assert stop.armed is True
    assert stop.update(True, 0.5) is False
    assert stop.update(True, 0.61) is True


def test_reenabling_with_closed_hand_allows_a_new_palm_hold() -> None:
    stop = OpenPalmEmergencyStop(hold_seconds=0.1, confirmation_frames=1)
    stop.set_enabled(False)
    stop.set_enabled(True, current_open_palm=False)

    assert stop.armed is True
    assert stop.update(True, 0.0) is False
    assert stop.update(True, 0.1) is True
