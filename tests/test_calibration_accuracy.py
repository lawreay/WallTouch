"""Tests for the nine-point calibration accuracy workflow."""

import pytest

from walltouch.calibration_accuracy import MIN_SAMPLE_COUNT, CalibrationAccuracySession


def make_samples(x: float, y: float, count: int = 30):
    return [(x + (index % 3 - 1) * 0.2, y + (index % 2 - 0.5) * 0.2) for index in range(count)]


def test_accuracy_grid_visits_nine_targets_in_row_major_order() -> None:
    session = CalibrationAccuracySession((1000, 500))
    session.start()

    targets = []
    while session.active:
        target = session.current_target
        assert target is not None
        targets.append(target[:2])
        session.capture(make_samples(*target[2]))

    assert targets == [
        (10, 10), (50, 10), (90, 10),
        (10, 50), (50, 50), (90, 50),
        (10, 90), (50, 90), (90, 90),
    ]
    assert session.is_complete


def test_uses_median_to_reject_an_isolated_sample_spike() -> None:
    session = CalibrationAccuracySession((1000, 500))
    session.start()
    samples = [(99.0, 49.0)] * 29 + [(900.0, 400.0)]

    result = session.capture(samples)

    assert result.measured_point == pytest.approx((99.0, 49.0))
    assert result.sample_count == 30
    assert result.sample_spread_px > 0


def test_rejects_insufficient_samples_without_advancing_target() -> None:
    session = CalibrationAccuracySession((1000, 500))
    session.start()

    with pytest.raises(ValueError, match=str(MIN_SAMPLE_COUNT)):
        session.capture([(10.0, 10.0)] * (MIN_SAMPLE_COUNT - 1))

    assert session.current_target is not None
    assert session.measurements == []


def test_rejects_non_finite_samples() -> None:
    session = CalibrationAccuracySession((1000, 500))
    session.start()

    with pytest.raises(ValueError, match="finite"):
        session.capture([(10.0, 10.0)] * 14 + [(float("nan"), 10.0)])


def test_summary_reports_mean_rms_and_max_error() -> None:
    session = CalibrationAccuracySession((1000, 500))
    session.start()

    for _ in range(9):
        target = session.current_target
        assert target is not None
        x, y = target[2]
        session.capture([(x + 3.0, y + 4.0)] * 20)

    summary = session.summary()

    assert summary.mean_error_px == pytest.approx(5.0)
    assert summary.rms_error_px == pytest.approx(5.0)
    assert summary.max_error_px == pytest.approx(5.0)


def test_cancel_discards_partial_results() -> None:
    session = CalibrationAccuracySession((1000, 500))
    session.start()
    target = session.current_target
    assert target is not None
    session.capture(make_samples(*target[2]))

    session.cancel()

    assert not session.active
    assert not session.is_complete
    assert session.measurements == []


@pytest.mark.parametrize("output_size", [(1, 720), (1280, 1), (0, 0)])
def test_rejects_invalid_output_size(output_size) -> None:
    with pytest.raises(ValueError, match="greater than one"):
        CalibrationAccuracySession(output_size)
