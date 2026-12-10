"""Debounced open-palm emergency-stop gesture state machine."""

from __future__ import annotations

from math import isfinite


class OpenPalmEmergencyStop:
    """Trigger once for a steady open palm, then require a closed-hand release."""

    def __init__(
        self,
        hold_seconds: float = 1.0,
        confirmation_frames: int = 5,
        release_frames: int = 3,
    ) -> None:
        if not isfinite(hold_seconds) or hold_seconds <= 0:
            raise ValueError("Hold duration must be finite and greater than zero.")
        if confirmation_frames < 1 or release_frames < 1:
            raise ValueError("Gesture frame counts must be at least one.")
        self.hold_seconds = hold_seconds
        self.confirmation_frames = confirmation_frames
        self.release_frames = release_frames
        self._enabled = True
        self._armed = True
        self._open_count = 0
        self._open_since: float | None = None
        self._release_count = 0
        self._last_timestamp: float | None = None

    @property
    def enabled(self) -> bool:
        """Whether open-palm emergency detection is enabled."""
        return self._enabled

    @property
    def armed(self) -> bool:
        """Whether the gesture can currently trigger an emergency stop."""
        return self._enabled and self._armed

    def set_enabled(self, enabled: bool, current_open_palm: bool | None = None) -> None:
        """Enable or disable palm detection without accepting an already-held palm.

        When re-enabled while an open palm is visible, a stable closed-hand release
        is required before a fresh open-palm hold can trigger.
        """
        if self._enabled == enabled:
            return
        self._enabled = enabled
        self._open_count = 0
        self._open_since = None
        self._release_count = 0
        if not enabled:
            self._armed = False
        else:
            self._armed = current_open_palm is not True

    def update(self, is_open_palm: bool | None, timestamp: float) -> bool:
        """Return True once after a confirmed palm is held for the configured duration.

        None means tracking is unavailable. Tracking loss cancels an in-progress
        hold, but cannot re-arm a stop that has already fired or been gated.
        """
        if not isfinite(timestamp):
            raise ValueError("Timestamp must be finite.")
        if self._last_timestamp is not None and timestamp < self._last_timestamp:
            self._open_count = 0
            self._open_since = None
            self._last_timestamp = timestamp
            return False
        self._last_timestamp = timestamp

        if not self._enabled:
            self._open_count = 0
            self._open_since = None
            return False

        if not self._armed:
            if is_open_palm is False:
                self._release_count += 1
                if self._release_count >= self.release_frames:
                    self._armed = True
                    self._release_count = 0
            else:
                self._release_count = 0
            return False

        if is_open_palm is not True:
            self._open_count = 0
            self._open_since = None
            return False

        self._open_count += 1
        if self._open_count < self.confirmation_frames:
            return False
        if self._open_since is None:
            self._open_since = timestamp
            return False
        if timestamp - self._open_since < self.hold_seconds:
            return False

        self._armed = False
        self._open_count = 0
        self._open_since = None
        return True
