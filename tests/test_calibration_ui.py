"""Tests for the interactive calibration session state."""

import pytest

from walltouch.calibration_ui import CalibrationSession


def test_collects_four_corners_in_order_and_activates_transform() -> None:
    session = CalibrationSession(output_size=(800, 600))
    session.begin()

    assert session.next_corner_label == "top-left"
    points = [(100, 50), (500, 50), (500, 350), (100, 350)]
    for point, expected_next in zip(
        points,
        ("top-right", "bottom-right", "bottom-left", None),
        strict=True,
    ):
        assert session.add_corner(point, (640, 480))
        assert session.next_corner_label == expected_next

    matrix = session.complete()
    assert matrix.shape == (3, 3)
    assert session.is_calibrated
    assert not session.collecting
    assert session.map((100, 50)) == pytest.approx((0, 0), abs=1e-3)


def test_requires_all_four_points_before_completion() -> None:
    session = CalibrationSession(output_size=(800, 600))
    session.begin()
    session.add_corner((10, 10), (640, 480))

    with pytest.raises(ValueError, match="all four"):
        session.complete()


def test_rejects_clicks_outside_camera_frame() -> None:
    session = CalibrationSession(output_size=(800, 600))
    session.begin()

    assert not session.add_corner((-1, 10), (640, 480))
    assert not session.add_corner((10, 480), (640, 480))
    assert session.corners == []


def test_restart_and_cancel_clear_previous_state() -> None:
    session = CalibrationSession(output_size=(800, 600))
    session.begin()
    session.add_corner((10, 10), (640, 480))
    session.restart()

    assert session.corners == []
    assert session.next_corner_label == "top-left"

    session.cancel()
    assert not session.collecting
    assert not session.is_calibrated
    assert session.next_corner_label is None


def test_ignores_clicks_when_not_collecting_or_after_four_points() -> None:
    session = CalibrationSession(output_size=(800, 600))
    assert not session.add_corner((10, 10), (640, 480))

    session.begin()
    for point in ((0, 0), (100, 0), (100, 100), (0, 100)):
        assert session.add_corner(point, (640, 480))
    assert not session.add_corner((50, 50), (640, 480))
