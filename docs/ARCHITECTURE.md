# WallTouch Architecture

## 1. Architecture approach
WallTouch is a local Python desktop application. Camera capture, hand tracking, preview rendering, coordinate transformation, gesture recognition, and operating-system input remain separate responsibilities. Do not introduce a plugin system, service architecture, database, or cloud dependency for this use case.

## 2. Current pipeline

```text
Webcam
  |
  v
Camera (OpenCV)
  |
  v
Mirrored BGR frame
  |
  v
MediaPipe Tasks Hand Landmarker (VIDEO mode)
  |
  +--> Hand observation (thumb tip, index tip, hand scale)
          |
          +--> Calibration homography --> Mapped projection coordinate
          |                                  |
          |                                  v
          |                           Safety-gated pointer controller
          |                                  |
          |                                  v
          |                           Windows desktop pointer
          |
          +--> Pinch distance --> Gesture state machine
                                     |
                                     v
                              Click intent (Phase 4)
                                     |
                                     v
                              Windows mouse button
```

The application processes one hand. The detector runs locally. Gesture recognition must consume landmark observations and produce intent; it must not call Windows APIs directly.

## 3. Module responsibilities

- `camera.py`: opens, reads from, and releases the webcam.
- `tracking.py`: converts BGR frames to RGB, runs MediaPipe Tasks, and extracts the hand landmarks required by pointer and gesture features.
- `visualization.py`: draws fingertip position, coordinates, FPS, calibration, pointer, and gesture status.
- `calibration.py`: validates four ordered camera-frame corners, builds a perspective homography, and maps camera pixels into projection coordinates.
- `calibration_ui.py`: manages four-corner selection, restart, and cancel.
- `pointer_control.py`: maps projection coordinates to desktop coordinates, applies smoothing/dead-zone behavior, and pauses movement during temporary tracking loss without disarming.
- `pointer.py`: provides the Windows `user32` adapter for pointer movement and, in Phase 4, explicit mouse-button operations.
- `gestures.py` (Phase 4): pure gesture calculations and state transitions. It must not import OpenCV, MediaPipe, or Windows APIs.
- `main.py`: coordinates startup, frame processing, calibration, pointer activation, gesture updates, stop, and shutdown.

Keep gesture math and state transitions independently unit-testable. Keep OS input behind a small backend protocol so tests can use a fake backend.

## 4. Coordinate systems
MediaPipe returns normalized coordinates in the range 0 to 1. Convert them to camera-frame pixels using the exact frame width and height before applying calibration. The preview frame is mirrored before detection, so calibration points must be captured in that same mirrored coordinate space.

Calibration corner order is top-left, top-right, bottom-right, bottom-left as seen in the mirrored camera preview. The destination rectangle uses pixel coordinates from (0, 0) to (width - 1, height - 1). Keep normalized camera coordinates, camera pixels, and projection pixels distinct.

The calibration transform is a planar homography. Points outside the calibrated quadrilateral may map outside the output rectangle; callers decide whether to reject or clamp them. Do not silently clamp in the math utility.

## 5. Calibration and pointer safety
Press C to start calibration. Click the four visible projection-surface corners in top-left, top-right, bottom-right, bottom-left order. Press Enter to calculate the transform, R to restart, or Esc to cancel. Calibration is held in memory for the current application session only.

After calibration, show the index fingertip and press P in the focused preview window to arm pointer movement. Space disables movement. During temporary tracking loss, movement pauses while the pointer remains armed and resumes automatically when the fingertip returns. Calibration restart, backend failure, and application shutdown disarm movement.

Camera movement after calibration invalidates the transform; recalibrate if the camera moves. Pointer movement targets the Windows primary display only.

## 6. Hand tracking and gesture inputs
Use the maintained MediaPipe Tasks Hand Landmarker API, not the removed legacy `mp.solutions.hands` API. The hand model returns 21 landmarks. The index fingertip is landmark 8 and thumb tip is landmark 4.

Phase 4 should expose a small immutable observation containing at least the normalized thumb tip, index fingertip, and a hand-relative scale reference (for example, wrist-to-middle-MCP distance). Do not pass the full MediaPipe result object into the gesture state machine.

Calculate thumb-index distance relative to hand scale rather than relying only on raw pixels. This reduces sensitivity to camera distance. Validate the chosen scale and thresholds against real camera samples before tuning defaults.

## 7. Phase 4 gesture state machine
The first gesture is pinch-to-click. Use separate pinch-engage and pinch-release thresholds (hysteresis) so noisy landmarks do not rapidly toggle the state. Require a stable pinch before generating one click intent. A click is one completed pinch cycle, not a repeated event on every frame while pinched.

Tracking loss must cancel an incomplete gesture safely. Pointer disarm, Space, calibration restart, backend failure, and shutdown must release any held mouse button. The state machine emits intent; the Windows adapter performs the actual button operation.

Drag is a separate, gated step. Do not add drag until pinch-to-click is reliable in physical testing. Right-click, double-click, multi-hand gestures, shortcuts, and user-configurable gesture mapping are out of scope for the first Phase 4 increment.

## 8. Privacy and security
- Camera frames are processed locally and are not recorded or uploaded by WallTouch by default.
- Do not add application-level analytics or telemetry.
- MediaPipe SDK metrics are a separate third-party consideration. Review available controls and disclose the outcome before release.
- Do not generate pointer or button actions until the user explicitly enables interaction.
- Keep configuration and logs free of personal image data.

## 9. Performance
The owner observed approximately 15-25 FPS during initial webcam testing. This is not a sustained benchmark. Measure sustained frame rate, end-to-end pointer latency, jitter, and calibration accuracy on target hardware before optimization. Prefer a stable and understandable pipeline over premature concurrency or GPU-specific complexity.
