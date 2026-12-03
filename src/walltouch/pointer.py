"""Windows desktop pointer operations used by the opt-in interaction phase."""

from __future__ import annotations

import ctypes
import sys


class PointerError(RuntimeError):
    """Raised when desktop pointer operations are unavailable or fail."""


class WindowsPointer:
    """Small wrapper around the Windows user32 pointer APIs."""

    def __init__(self) -> None:
        if sys.platform != "win32":
            raise PointerError("Desktop pointer control is currently supported on Windows only.")
        try:
            self._user32 = ctypes.WinDLL("user32", use_last_error=True)
        except OSError as error:
            raise PointerError("Could not load the Windows user32 pointer API.") from error

    def screen_size(self) -> tuple[int, int]:
        """Return the primary desktop width and height in pixels."""
        width = int(self._user32.GetSystemMetrics(0))
        height = int(self._user32.GetSystemMetrics(1))
        if width <= 1 or height <= 1:
            raise PointerError("Windows returned an invalid desktop resolution.")
        return width, height

    def move_to(self, x: int, y: int) -> None:
        """Move the system pointer to an absolute desktop pixel coordinate."""
        if not self._user32.SetCursorPos(int(x), int(y)):
            error_code = ctypes.get_last_error()
            raise PointerError(
                f"Windows could not move the pointer (error code {error_code})."
            )

    def left_button_down(self) -> None:
        """Press the primary mouse button."""
        self._user32.mouse_event(0x0002, 0, 0, 0, 0)

    def left_button_up(self) -> None:
        """Release the primary mouse button."""
        self._user32.mouse_event(0x0004, 0, 0, 0, 0)
