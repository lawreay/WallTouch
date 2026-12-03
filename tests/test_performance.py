"""Tests for rolling, in-memory performance diagnostics."""

import pytest

from walltouch.performance import PerformanceMonitor


def test_fps_uses_rolling_timestamp_window() -> None:
    monitor = PerformanceMonitor(window_size=3)

    assert monitor.update(1.0, None).fps == 0.0
    assert monitor.update(1.1, None).fps == pytest.approx(10.0)
    assert monitor.update(1.2, None).fps == pytest.approx(10.0)
    assert monitor.update(1.3, None).fps == pytest.approx(10.0)


def test_fingertip_jitter_is_zero_for_stationary_point() -> None:
    monitor = PerformanceMonitor()

    monitor.update(1.0, (400.0, 300.0))
    snapshot = monitor.update(1.1, (400.0, 300.0))

    assert snapshot.fingertip_jitter_px == pytest.approx(0.0)


def test_fingertip_jitter_is_rms_radial_deviation() -> None:
    monitor = PerformanceMonitor()

    monitor.update(1.0, (0.0, 0.0))
    snapshot = monitor.update(1.1, (2.0, 0.0))

    assert snapshot.fingertip_jitter_px == pytest.approx(1.0)


def test_tracking_loss_clears_jitter_samples_but_keeps_fps() -> None:
    monitor = PerformanceMonitor()

    monitor.update(1.0, (10.0, 10.0))
    monitor.update(1.1, (12.0, 10.0))
    snapshot = monitor.update(1.2, None)

    assert snapshot.fingertip_jitter_px is None
    assert snapshot.fps == pytest.approx(10.0)


def test_jitter_uses_only_latest_window() -> None:
    monitor = PerformanceMonitor(window_size=2)

    monitor.update(1.0, (0.0, 0.0))
    monitor.update(1.1, (100.0, 0.0))
    snapshot = monitor.update(1.2, (100.0, 0.0))

    assert snapshot.fingertip_jitter_px == pytest.approx(0.0)


def test_reset_clears_metrics() -> None:
    monitor = PerformanceMonitor()
    monitor.update(1.0, (0.0, 0.0))
    monitor.update(1.1, (2.0, 0.0))

    monitor.reset()
    snapshot = monitor.update(2.0, (20.0, 20.0))

    assert snapshot.fps == 0.0
    assert snapshot.fingertip_jitter_px is None


@pytest.mark.parametrize("window_size", [0, 1])
def test_rejects_window_smaller_than_two_samples(window_size: int) -> None:
    with pytest.raises(ValueError, match="at least two"):
        PerformanceMonitor(window_size=window_size)


def test_rejects_non_increasing_timestamps() -> None:
    monitor = PerformanceMonitor()
    monitor.update(1.0, None)

    with pytest.raises(ValueError, match="strictly increasing"):
        monitor.update(1.0, None)


def test_rejects_non_finite_samples_without_corrupting_state() -> None:
    monitor = PerformanceMonitor()
    monitor.update(1.0, (10.0, 10.0))

    with pytest.raises(ValueError, match="finite"):
        monitor.update(1.1, (float("nan"), 10.0))

    snapshot = monitor.update(1.2, (10.0, 10.0))
    assert snapshot.fps == pytest.approx(5.0)
    assert snapshot.fingertip_jitter_px == pytest.approx(0.0)
