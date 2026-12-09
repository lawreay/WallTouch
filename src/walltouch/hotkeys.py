"""Global keyboard safety controls for the Windows desktop application."""

import collections.abc
import ctypes
import sys


VK_CONTROL = 0x11
VK_SHIFT = 0x10
VK_F12 = 0x7B
KEY_DOWN_MASK = 0x8000


class GlobalEmergencyStop:
    """Detect a rising edge of Ctrl+Shift+F12 regardless of foreground window."""

    def __init__(self, key_state: collections.abc.Callable[[int], int] | None = None) -> None:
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
            for key in (VK_CONTROL, VK_SHIFT, VK_F12)
        )
        triggered = pressed and not self._was_pressed
        self._was_pressed = pressed
        return triggered
