"""Rolling, in-memory runtime metrics for hardware diagnostics."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from math import hypot, isfinite, sqrt

from walltouch.calibration import Point2D


@dataclass(frozen=True)
class PerformanceSnapshot:
    """Metrics calculated from the most recent application frames."""

    fps: float
    fingertip_jitter_px: float | None


class PerformanceMonitor:
    """Calculate rolling frame rate and mapped fingertip variation.

    Fingertip jitter is the RMS radial deviation from the rolling centroid.
    It is meaningful only while the user holds the fingertip stationary.
    Samples stay in memory and are never written to disk.
    """

    def __init__(self, window_size: int = 30) -> None:
        if window_size < 2:
            raise ValueError("Performance window must contain at least two samples.")
        self._timestamps: deque[float] = deque(maxlen=window_size)
        self._points: deque[Point2D] = deque(maxlen=window_size)

    def update(
        self,
        timestamp: float,
        mapped_point: Point2D | None,
    ) -> PerformanceSnapshot:
        """Add one frame sample and return the current rolling metrics."""
        if not isfinite(timestamp):
            raise ValueError("Performance timestamp must be finite.")
        if self._timestamps and timestamp <= self._timestamps[-1]:
            raise ValueError("Performance timestamps must be strictly increasing.")

        if mapped_point is not None:
            x, y = mapped_point
            if not isfinite(x) or not isfinite(y):
                raise ValueError("Mapped point must contain finite coordinates.")

        self._timestamps.append(timestamp)
        if mapped_point is None:
            self._points.clear()
        else:
            self._points.append((float(mapped_point[0]), float(mapped_point[1])))

        fps = 0.0
        if len(self._timestamps) >= 2:
            elapsed = self._timestamps[-1] - self._timestamps[0]
            if elapsed > 0:
                fps = (len(self._timestamps) - 1) / elapsed

        jitter = self._calculate_jitter()
        return PerformanceSnapshot(fps=fps, fingertip_jitter_px=jitter)

    def reset(self) -> None:
        """Clear all samples, for example after restarting calibration."""
        self._timestamps.clear()
        self._points.clear()

    def _calculate_jitter(self) -> float | None:
        if len(self._points) < 2:
            return None

        mean_x = sum(point[0] for point in self._points) / len(self._points)
        mean_y = sum(point[1] for point in self._points) / len(self._points)
        mean_squared_radius = sum(
            hypot(x - mean_x, y - mean_y) ** 2 for x, y in self._points
        ) / len(self._points)
        return sqrt(mean_squared_radius)
