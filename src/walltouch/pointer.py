"""Windows desktop pointer operations used by the opt-in interaction phase."""

from __future__ import annotations

import ctypes
import sys
from ctypes import wintypes


class _MouseInput(ctypes.Structure):
    """Windows MOUSEINPUT structure."""

    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouse_data", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("extra_info", ctypes.c_size_t),
    ]


class _InputUnion(ctypes.Union):
    """INPUT union containing mouse input."""

    _fields_ = [("mouse", _MouseInput)]


class _Input(ctypes.Structure):
    """Windows INPUT structure."""

    _anonymous_ = ("payload",)
    _fields_ = [("type", wintypes.DWORD), ("payload", _InputUnion)]


class PointerError(RuntimeError):
    """Raised when desktop pointer operations are unavailable or fail."""


class WindowsPointer:
    """Small wrapper around the Windows user32 pointer APIs."""

    INPUT_MOUSE = 0
    MOUSEEVENTF_LEFTDOWN = 0x0002
    MOUSEEVENTF_LEFTUP = 0x0004

    def __init__(self) -> None:
        if sys.platform != "win32":
            raise PointerError("Desktop pointer control is currently supported on Windows only.")
        try:
            self._user32 = ctypes.WinDLL("user32", use_last_error=True)
        except OSError as error:
            raise PointerError("Could not load the Windows user32 pointer API.") from error

        self._user32.SendInput.argtypes = (
            wintypes.UINT,
            ctypes.POINTER(_Input),
            ctypes.c_int,
        )
        self._user32.SendInput.restype = wintypes.UINT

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

    def _send_mouse_input(self, flags: int) -> None:
        """Send one mouse event and fail if Windows does not accept it."""
        event = _Input(
            type=self.INPUT_MOUSE,
            mouse=_MouseInput(
                dx=0,
                dy=0,
                mouse_data=0,
                flags=flags,
                time=0,
                extra_info=0,
            ),
        )
        sent = self._user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(_Input))
        if sent != 1:
            error_code = ctypes.get_last_error()
            raise PointerError(
                f"Windows did not accept the mouse event (error code {error_code})."
            )

    def left_button_down(self) -> None:
        """Press the primary mouse button."""
        self._send_mouse_input(self.MOUSEEVENTF_LEFTDOWN)

    def left_button_up(self) -> None:
        """Release the primary mouse button."""
        self._send_mouse_input(self.MOUSEEVENTF_LEFTUP)
