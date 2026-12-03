"""Pure gesture recognition state machines."""

from __future__ import annotations

from math import isfinite


class PinchClickDetector:
    """Emit one click intent after a stable pinch, then wait for stable release.

    Thresholds are normalized thumb-to-index distance divided by wrist-to-middle-MCP
    distance. Defaults are provisional and require physical testing on target hardware.
    """

    def __init__(
        self,
        engage_threshold: float = 0.35,
        release_threshold: float = 0.55,
        activation_frames: int = 3,
        release_frames: int = 2,
    ) -> None:
        if not isfinite(engage_threshold) or engage_threshold <= 0:
            raise ValueError("Engage threshold must be finite and greater than zero.")
        if not isfinite(release_threshold) or release_threshold <= engage_threshold:
            raise ValueError("Release threshold must be finite and greater than engage threshold.")
        if activation_frames < 1:
            raise ValueError("Activation frames must be at least one.")
        if release_frames < 1:
            raise ValueError("Release frames must be at least one.")

        self.engage_threshold = engage_threshold
        self.release_threshold = release_threshold
        self.activation_frames = activation_frames
        self.release_frames = release_frames
        self._pinched = False
        self._awaiting_release = False
        self._engage_count = 0
        self._release_count = 0

    @property
    def pinched(self) -> bool:
        """Whether a stable pinch is currently latched."""
        return self._pinched

    @property
    def awaiting_release(self) -> bool:
        """Whether a fresh stable release is required before another pinch."""
        return self._awaiting_release

    @property
    def pointer_suppressed(self) -> bool:
        """Whether pointer movement should pause during pinch engagement or hold."""
        return self._pinched or self._engage_count > 0 or self._awaiting_release

    def reset(self) -> None:
        """Cancel the current gesture and require a fresh release before re-arming."""
        self._pinched = False
        self._awaiting_release = True
        self._engage_count = 0
        self._release_count = 0

    def update(self, normalized_distance: float | None, enabled: bool = True) -> bool:
        """Return True once when a stable pinch begins; otherwise return False."""
        if not enabled or normalized_distance is None:
            self.reset()
            return False

        if not isfinite(normalized_distance) or normalized_distance < 0:
            raise ValueError("Pinch distance must be finite and non-negative.")

        if self._awaiting_release:
            if normalized_distance >= self.release_threshold:
                self._release_count += 1
                if self._release_count >= self.release_frames:
                    self._awaiting_release = False
                    self._release_count = 0
            else:
                self._release_count = 0
            return False

        if not self._pinched:
            if normalized_distance <= self.engage_threshold:
                self._engage_count += 1
                if self._engage_count >= self.activation_frames:
                    self._pinched = True
                    self._engage_count = 0
                    return True
            else:
                self._engage_count = 0
            return False

        if normalized_distance >= self.release_threshold:
            self._release_count += 1
            if self._release_count >= self.release_frames:
                self._pinched = False
                self._release_count = 0
        else:
            self._release_count = 0
        return False
