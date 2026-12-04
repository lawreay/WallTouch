"""Repeatable nine-point calibration accuracy measurements."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from math import isfinite, sqrt
from statistics import median

from walltouch.calibration import Point2D

GRID_PERCENTAGES = (10, 50, 90)
MIN_SAMPLE_COUNT = 15


@dataclass(frozen=True)
class AccuracyMeasurement:
    """Measured mapping error for one physical reference point."""

    target_number: int
    target_x_percent: int
    target_y_percent: int
    expected_point: Point2D
    measured_point: Point2D
    error_px: float
    sample_spread_px: float
    sample_count: int


@dataclass(frozen=True)
class AccuracySummary:
    """Aggregate error statistics for a completed nine-point check."""

    mean_error_px: float
    rms_error_px: float
    max_error_px: float


@dataclass
class CalibrationAccuracySession:
    """Collect robust mapped-point samples at a 3-by-3 reference grid."""

    output_size: tuple[int, int]
    measurements: list[AccuracyMeasurement] = field(default_factory=list)
    active: bool = False

    def __post_init__(self) -> None:
        width, height = self.output_size
        if width <= 1 or height <= 1:
            raise ValueError("Output width and height must both be greater than one.")

    @property
    def target_count(self) -> int:
        """Number of reference points in the accuracy grid."""
        return len(GRID_PERCENTAGES) ** 2

    @property
    def current_target(self) -> tuple[int, int, Point2D] | None:
        """Return the current target's percentages and expected output pixel."""
        if not self.active or len(self.measurements) >= self.target_count:
            return None

        index = len(self.measurements)
        x_percent = GRID_PERCENTAGES[index % len(GRID_PERCENTAGES)]
        y_percent = GRID_PERCENTAGES[index // len(GRID_PERCENTAGES)]
        width, height = self.output_size
        expected = (
            x_percent / 100.0 * (width - 1),
            y_percent / 100.0 * (height - 1),
        )
        return x_percent, y_percent, expected

    @property
    def is_complete(self) -> bool:
        """Whether all nine reference points have been measured."""
        return len(self.measurements) == self.target_count and not self.active

    def start(self) -> None:
        """Start a fresh accuracy check."""
        self.measurements.clear()
        self.active = True

    def cancel(self) -> None:
        """Discard an incomplete accuracy check."""
        self.measurements.clear()
        self.active = False

    def capture(self, samples: Sequence[Point2D]) -> AccuracyMeasurement:
        """Capture one target using the coordinate-wise median of recent samples."""
        target = self.current_target
        if target is None:
            raise ValueError("No active calibration accuracy target.")
        if len(samples) < MIN_SAMPLE_COUNT:
            raise ValueError(
                f"Hold your fingertip steady until at least {MIN_SAMPLE_COUNT} samples are ready."
            )

        points: list[Point2D] = []
        for point in samples:
            if len(point) != 2 or not all(isfinite(value) for value in point):
                raise ValueError("Accuracy samples must contain finite 2D points.")
            points.append((float(point[0]), float(point[1])))

        measured = (
            float(median(point[0] for point in points)),
            float(median(point[1] for point in points)),
        )
        x_percent, y_percent, expected = target
        squared_spread = [
            (point[0] - measured[0]) ** 2 + (point[1] - measured[1]) ** 2
            for point in points
        ]
        spread = sqrt(sum(squared_spread) / len(squared_spread))
        error = sqrt(
            (measured[0] - expected[0]) ** 2
            + (measured[1] - expected[1]) ** 2
        )
        measurement = AccuracyMeasurement(
            target_number=len(self.measurements) + 1,
            target_x_percent=x_percent,
            target_y_percent=y_percent,
            expected_point=expected,
            measured_point=measured,
            error_px=error,
            sample_spread_px=spread,
            sample_count=len(points),
        )
        self.measurements.append(measurement)
        if self.is_complete or len(self.measurements) == self.target_count:
            self.active = False
        return measurement

    def summary(self) -> AccuracySummary:
        """Return aggregate error statistics after all nine targets are captured."""
        if not self.is_complete:
            raise ValueError("Complete all nine targets before requesting a summary.")

        errors = [measurement.error_px for measurement in self.measurements]
        return AccuracySummary(
            mean_error_px=sum(errors) / len(errors),
            rms_error_px=sqrt(sum(error**2 for error in errors) / len(errors)),
            max_error_px=max(errors),
        )
