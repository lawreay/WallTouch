"""Global keyboard safety controls for the Windows desktop application."""

from __future__ import annotations

import ctypes
import sys
from collections.abc import Callable


VK_CONTROL = 0x11
VK_MENU = 0x12
VK_SPACE = 0x20
KEY_DOWN_MASK = 0x8000


class GlobalEmergencyStop:
    """Detect a rising edge of Ctrl+Alt+Space regardless of foreground window.

    The key-state function is injectable so chord handling can be tested without
    Windows or synthesizing real keyboard input.
    """

    def __init__(self, key_state: Callable[[int], int] | None = None) -> None:
        if key_state is None:
            if sys.platform != "win32":
                raise OSError("Global emergency stop is supported on Windows only.")
            try:
                user32 = ctypes.WinDLL("user32", use_last_error=True)
            except OSError as error:
                raise OSError("Could not load the Windows keyboard API.") from error

            self._user32 = user32
            get_async_key_state = user32.GetAsyncKeyState
            get_async_key_state.argtypes = (ctypes.c_int,)
            get_async_key_state.restype = ctypes.c_short
            self._key_state = get_async_key_state
        else:
            self._key_state = key_state

        self._was_pressed = False

    def poll(self) -> bool:
        """Return True once when the full emergency chord transitions to pressed."""
        pressed = all(
            self._key_state(key) & KEY_DOWN_MASK
            for key in (VK_CONTROL, VK_MENU, VK_SPACE)
        )
        triggered = pressed and not self._was_pressed
        self._was_pressed = pressed
        return triggered
