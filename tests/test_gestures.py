"""Tests for the pure pinch-to-click state machine."""

import pytest

from walltouch.gestures import PinchClickDetector


def test_emits_one_click_after_stable_pinch() -> None:
    detector = PinchClickDetector(activation_frames=3)

    assert detector.update(0.2) is False
    assert detector.update(0.2) is False
    assert detector.update(0.2) is True
    assert detector.pinched is True


def test_does_not_repeat_click_while_pinch_is_held() -> None:
    detector = PinchClickDetector(activation_frames=2)

    assert detector.update(0.2) is False
    assert detector.update(0.2) is True
    assert detector.update(0.1) is False
    assert detector.update(0.1) is False
    assert detector.pinched is True


def test_noise_above_engage_threshold_resets_activation_counter() -> None:
    detector = PinchClickDetector(activation_frames=3)

    assert detector.update(0.2) is False
    assert detector.update(0.4) is False
    assert detector.update(0.2) is False
    assert detector.update(0.2) is False
    assert detector.update(0.2) is True


def test_engage_and_release_threshold_boundaries_are_inclusive() -> None:
    detector = PinchClickDetector(activation_frames=1, release_frames=1)

    assert detector.update(0.35) is True
    assert detector.update(0.55) is False
    assert detector.pinched is False


def test_hysteresis_prevents_release_near_engage_threshold() -> None:
    detector = PinchClickDetector(activation_frames=1, release_frames=2)

    assert detector.update(0.2) is True
    assert detector.update(0.4) is False
    assert detector.pinched is True
    assert detector.update(0.6) is False
    assert detector.pinched is True
    assert detector.update(0.4) is False
    assert detector.pinched is True


def test_stable_release_allows_a_new_click_cycle() -> None:
    detector = PinchClickDetector(activation_frames=1, release_frames=2)

    assert detector.update(0.2) is True
    assert detector.update(0.6) is False
    assert detector.update(0.6) is False
    assert detector.pinched is False
    assert detector.update(0.2) is True


def test_tracking_loss_cancels_an_incomplete_pinch_until_release() -> None:
    detector = PinchClickDetector(activation_frames=3, release_frames=2)

    assert detector.update(0.2) is False
    assert detector.update(None) is False
    assert detector.awaiting_release is True
    assert detector.pointer_suppressed is True
    assert detector.update(0.2) is False
    assert detector.update(0.2) is False
    assert detector.update(0.6) is False
    assert detector.update(0.6) is False
    assert detector.update(0.2) is False
    assert detector.update(0.2) is False
    assert detector.update(0.2) is True


def test_tracking_loss_does_not_retrigger_a_held_pinch() -> None:
    detector = PinchClickDetector(activation_frames=1, release_frames=2)

    assert detector.update(0.2) is True
    assert detector.update(None) is False
    assert detector.pinched is False
    assert detector.awaiting_release is True
    assert detector.update(0.2) is False
    assert detector.update(0.2) is False
    assert detector.update(0.6) is False
    assert detector.pointer_suppressed is True
    assert detector.update(0.6) is False
    assert detector.pointer_suppressed is False
    assert detector.update(0.2) is True


def test_disarmed_detector_requires_release_before_rearming() -> None:
    detector = PinchClickDetector(activation_frames=1, release_frames=2)

    assert detector.update(0.2) is True
    assert detector.update(0.2, enabled=False) is False
    assert detector.pinched is False
    assert detector.update(0.2) is False
    assert detector.update(0.6) is False
    assert detector.update(0.6) is False
    assert detector.update(0.2) is True


@pytest.mark.parametrize("distance", [-0.1, float("nan"), float("inf")])
def test_rejects_invalid_pinch_distance(distance: float) -> None:
    detector = PinchClickDetector()

    with pytest.raises(ValueError, match="Pinch distance"):
        detector.update(distance)


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"engage_threshold": 0.0}, "Engage threshold"),
        ({"engage_threshold": float("nan")}, "Engage threshold"),
        ({"release_threshold": 0.3}, "Release threshold"),
        ({"activation_frames": 0}, "Activation frames"),
        ({"release_frames": 0}, "Release frames"),
    ],
)
def test_rejects_invalid_configuration(kwargs: dict[str, object], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        PinchClickDetector(**kwargs)


def test_pointer_is_suppressed_while_pinch_is_engaging_or_held() -> None:
    detector = PinchClickDetector(activation_frames=2)

    assert detector.pointer_suppressed is False
    assert detector.update(0.2) is False
    assert detector.pointer_suppressed is True
    assert detector.update(0.2) is True
    assert detector.pointer_suppressed is True
    detector.update(0.6)
    detector.update(0.6)
    assert detector.pointer_suppressed is False

