# ADR-0002: Windows-native pointer adapter

- **Status:** Accepted for Phase 3
- **Date:** 2026-12-02

## Context

WallTouch's first supported desktop target is Windows 10/11. Phase 3 needs absolute pointer movement, but adding a cross-platform input dependency would increase the runtime surface before another operating system is supported.

## Decision

Use the Windows `user32` APIs through Python's standard-library `ctypes` module. Keep this platform-specific adapter in `pointer.py` and keep coordinate mapping, smoothing, dead-zone handling, and safety state in the platform-independent `pointer_control.py` module.

Pointer movement is disabled at startup. The user must complete calibration and press P in the focused preview window to enable it. Space stops movement. Tracking loss, calibration restart, backend failure, and application shutdown disarm the controller. Phase 3 targets the Windows primary display only.

## Consequences

### Positive
- No additional runtime dependency.
- Clear separation between platform integration and pointer safety logic.
- The controller can be tested with a fake pointer backend without moving the real desktop cursor.

### Trade-offs
- Pointer movement is Windows-only.
- Secondary-monitor selection is not supported in this phase.
- Ordinary workflow keys, including P and Space, require preview focus. The emergency chord is Windows-only and depends on the application loop continuing to run.

## Revisit when

Revisit the adapter if WallTouch adds supported operating systems, needs explicit monitor selection, or hardware testing shows that primary-display mapping is insufficient.
