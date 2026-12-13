"""Safety-gated left-button hold controller for pinch-to-drag."""

from __future__ import annotations

from walltouch.pointer_control import ClickBackend


class MouseDragController:
    """Own a left-button hold across frames and retry failed releases.

    The caller supplies stable pinch transitions from PinchClickDetector. This
    controller never interprets camera data and never moves the pointer.
    """

    def __init__(self, backend: ClickBackend) -> None:
        self._backend = backend
        self._button_may_be_down = False
        self._release_pending = False

    @property
    def active(self) -> bool:
        """Whether a drag press is currently held without a pending release."""
        return self._button_may_be_down and not self._release_pending

    @property
    def release_pending(self) -> bool:
        """Whether a mouse-up must still be attempted."""
        return self._release_pending

    def update(self, pinch_started: bool, pinched: bool) -> None:
        """Apply one detector update, retrying release before accepting new input."""
        if self._release_pending:
            self.release()
            return
        if self._button_may_be_down:
            if not pinched:
                self.release()
            return
        if not pinch_started:
            return

        # Mark ownership before SendInput: Windows may accept the event even if
        # the API wrapper reports failure, so always attempt the matching up.
        self._button_may_be_down = True
        try:
            self._backend.left_button_down()
        except Exception:
            try:
                self.release()
            except Exception:
                # Keep release_pending set. The caller will retry on later frames.
                pass
            raise

    def release(self) -> None:
        """Release a possibly-held button; preserve pending state on failure."""
        if not self._button_may_be_down:
            return
        self._release_pending = True
        self._backend.left_button_up()
        self._button_may_be_down = False
        self._release_pending = False
