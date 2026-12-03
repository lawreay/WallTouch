"""Tests for safe pointer activation preconditions."""

from walltouch.main import pointer_activation_error


def test_pointer_activation_requires_completed_calibration() -> None:
    assert pointer_activation_error(False, None) == (
        "Complete projection calibration before enabling the pointer."
    )


def test_pointer_activation_requires_a_visible_fingertip() -> None:
    assert pointer_activation_error(True, None) == (
        "No fingertip detected. Move your hand into view, then press P to enable the pointer."
    )


def test_pointer_activation_is_allowed_with_calibration_and_fingertip() -> None:
    assert pointer_activation_error(True, (320.0, 240.0)) is None
