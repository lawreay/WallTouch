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

    @property
    def active(self) -> bool:
        """Whether a drag press may currently be held."""
        return self._button_may_be_down

    @property
    def release_pending(self) -> bool:
        """Whether a mouse-up must still be attempted."""
        return self._button_may_be_down

    def update(self, pinch_started: bool, pinched: bool) -> None:
        """Apply one detector update, blocking new presses while release is pending."""
        if self._button_may_be_down and not pinched:
            self.release()
            return
        if self._button_may_be_down or not pinch_started:
            return

        # Mark ownership before SendInput: Windows may accept the event even if
        # the API wrapper reports failure, so always attempt the matching up.
        self._button_may_be_down = True
        try:
            self._backend.left_button_down()
        except Exception:
            try:
                self.release()
            finally:
                raise

    def release(self) -> None:
        """Release a possibly-held button; preserve pending state on failure."""
        if not self._button_may_be_down:
            return
        self._backend.left_button_up()
        self._button_may_be_down = False
