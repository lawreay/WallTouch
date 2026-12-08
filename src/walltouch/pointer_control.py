"""Safety-gated mapping and smoothing for desktop pointer movement."""

from __future__ import annotations

from collections import deque
from math import hypot, isfinite
from statistics import median
from typing import Protocol

from walltouch.calibration import Point2D


class PointerBackend(Protocol):
    """Operating-system pointer operations required by the controller."""

    def screen_size(self) -> tuple[int, int]:
        """Return desktop dimensions in pixels."""

    def move_to(self, x: int, y: int) -> None:
        """Move the desktop pointer to an absolute pixel coordinate."""


class PointerController:
    """Map calibrated projection points to a safely gated desktop pointer."""

    def __init__(
        self,
        backend: PointerBackend,
        smoothing: float = 0.35,
        dead_zone: float = 1.5,
    ) -> None:
        if not 0.0 < smoothing <= 1.0:
            raise ValueError("Smoothing must be greater than zero and at most one.")
        if not isfinite(dead_zone) or dead_zone < 0.0:
            raise ValueError("Dead zone must be a finite, non-negative number.")

        self._backend = backend
        self._smoothing = smoothing
        self._dead_zone = dead_zone
        self._enabled = False
        self._filtered: tuple[float, float] | None = None
        self._last_sent: tuple[int, int] | None = None
        self._recent_targets: deque[tuple[int, int]] = deque(maxlen=3)

    @property
    def enabled(self) -> bool:
        """Whether pointer movement is currently armed."""
        return self._enabled

    def enable(self) -> None:
        """Arm pointer movement and reset previous smoothing state."""
        self._reset()
        self._enabled = True

    def disable(self) -> None:
        """Disarm pointer movement and discard smoothing history."""
        self._enabled = False
        self._reset()

    def update(
        self,
        mapped_point: Point2D | None,
        projection_size: tuple[int, int],
        suspended: bool = False,
    ) -> tuple[int, int] | None:
        """Move for a mapped point, optionally holding position during a gesture.

        A three-sample coordinate median rejects isolated landmark spikes before
        exponential smoothing. Suspending preserves filter history and the last
        cursor position while a pinch is being formed or held.
        """
        if not self._enabled:
            return None
        if suspended:
            return self._last_sent
        if mapped_point is None:
            # Keep the explicit user activation armed; simply pause movement.
            # The next detected fingertip can resume movement without another P press.
            self._reset()
            return None

        projection_width, projection_height = projection_size
        if projection_width <= 1 or projection_height <= 1:
            raise ValueError("Projection dimensions must both be greater than one.")

        try:
            screen_width, screen_height = self._backend.screen_size()
            if screen_width <= 1 or screen_height <= 1:
                raise ValueError("Desktop dimensions must both be greater than one.")

            mapped_x, mapped_y = mapped_point
            target_x = round(mapped_x / (projection_width - 1) * (screen_width - 1))
            target_y = round(mapped_y / (projection_height - 1) * (screen_height - 1))
            target = (
                min(max(target_x, 0), screen_width - 1),
                min(max(target_y, 0), screen_height - 1),
            )
            self._recent_targets.append(target)
            if len(self._recent_targets) == self._recent_targets.maxlen:
                target = (
                    round(median(point[0] for point in self._recent_targets)),
                    round(median(point[1] for point in self._recent_targets)),
                )

            if self._filtered is None:
                filtered = (float(target[0]), float(target[1]))
            else:
                filtered = (
                    self._filtered[0] + self._smoothing * (target[0] - self._filtered[0]),
                    self._filtered[1] + self._smoothing * (target[1] - self._filtered[1]),
                )
            self._filtered = filtered

            candidate = (round(filtered[0]), round(filtered[1]))
            if self._last_sent is not None:
                distance = hypot(
                    candidate[0] - self._last_sent[0],
                    candidate[1] - self._last_sent[1],
                )
                if distance < self._dead_zone:
                    return self._last_sent

            self._backend.move_to(*candidate)
        except Exception:
            self.disable()
            raise

        self._last_sent = candidate
        return candidate

    def _reset(self) -> None:
        self._filtered = None
        self._last_sent = None
        self._recent_targets.clear()


class ClickBackend(Protocol):
    """Mouse-button operations required by the click controller."""

    def left_button_down(self) -> None:
        """Press the primary mouse button."""

    def left_button_up(self) -> None:
        """Release the primary mouse button."""


class MouseClickController:
    """Issue a single left click and retry release if a press path fails."""

    def __init__(self, backend: ClickBackend) -> None:
        self._backend = backend
        self._button_may_be_down = False

    def click(self) -> None:
        """Press and release once; release is attempted even if press raises."""
        if self._button_may_be_down:
            self.release()
        self._button_may_be_down = True
        try:
            self._backend.left_button_down()
        finally:
            self.release()

    def release(self) -> None:
        """Release the button only when this controller may have pressed it."""
        if not self._button_may_be_down:
            return
        self._backend.left_button_up()
        self._button_may_be_down = False

    @property
    def button_may_be_down(self) -> bool:
        """Whether a release should still be attempted."""
        return self._button_may_be_down


class CalibrationInteractionRestore:
    """Restore previously armed pointer/click intent after successful recalibration."""

    def __init__(self) -> None:
        self._captured = False
        self._pointer_was_enabled = False
        self._clicks_were_enabled = False
        self._pending = False

    @property
    def pending(self) -> bool:
        """Whether a completed calibration is waiting for a visible fingertip."""
        return self._pending

    def capture(self, pointer_enabled: bool, clicks_enabled: bool) -> None:
        """Remember interaction intent once when a calibration sequence begins."""
        if self._captured:
            return
        self._captured = True
        self._pointer_was_enabled = pointer_enabled
        self._clicks_were_enabled = pointer_enabled and clicks_enabled

    def calibration_completed(self) -> None:
        """Queue restoration only when pointer movement was armed beforehand."""
        self._pending = self._captured and self._pointer_was_enabled
        if not self._pending:
            self.cancel()

    def restore_if_ready(self, fingertip_available: bool) -> bool | None:
        """Return the prior click-arming state when a safe restore can occur."""
        if not self._pending or not fingertip_available:
            return None
        clicks_were_enabled = self._clicks_were_enabled
        self.cancel()
        return clicks_were_enabled

    def cancel(self) -> None:
        """Discard remembered intent after an explicit stop or workflow change."""
        self._captured = False
        self._pointer_was_enabled = False
        self._clicks_were_enabled = False
        self._pending = False



class AccuracyCheckInteractionActivation:
    """Arm pointer and pinch clicks after a completed accuracy check."""

    def __init__(self) -> None:
        self._pending = False

    @property
    def pending(self) -> bool:
        """Whether a completed accuracy check is waiting for safe activation."""
        return self._pending

    def request(self) -> None:
        """Queue automatic activation for the current accuracy check."""
        self._pending = True

    def activate_if_ready(
        self,
        accuracy_complete: bool,
        fingertip_available: bool,
        button_released: bool,
    ) -> bool:
        """Return true once completion and all input-safety conditions are met."""
        if not (
            self._pending
            and accuracy_complete
            and fingertip_available
            and button_released
        ):
            return False
        self.cancel()
        return True

    def cancel(self) -> None:
        """Cancel automatic activation after an explicit user action."""
        self._pending = False
