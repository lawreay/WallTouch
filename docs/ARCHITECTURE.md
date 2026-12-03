# WallTouch Architecture

## 1. Architecture approach
WallTouch is a local Python desktop application. Camera capture, hand tracking, preview rendering, coordinate transformation, interaction decisions, and operating-system input remain separate responsibilities. Do not introduce a plugin system, service architecture, database, or cloud dependency for this use case.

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
  v
Index fingertip landmark (index 8)
  |
  +--> Calibration session (four camera-preview clicks)
          |
          v
      Homography transform
          |
          v
      Mapped projection coordinate
          |
          v
      Safety-gated pointer controller
          |
          v
      Windows primary desktop pointer
```

The app uses MediaPipe VIDEO mode and supplies monotonically increasing millisecond timestamps for frames. It processes one hand and displays the first detected hand's index fingertip.

## 3. Module responsibilities

- `camera.py`: opens, reads from, and releases the webcam.
- `tracking.py`: converts BGR frames to RGB, runs MediaPipe Tasks, and extracts the normalized index fingertip.
- `visualization.py`: draws fingertip position, coordinates, tracking status, FPS, selected calibration corners, and the mapped projection preview.
- `calibration.py`: validates four ordered camera-frame corners, builds a perspective homography, and maps camera pixel points into projection coordinates.
- `calibration_ui.py`: manages the four-corner calibration session state and prevents incomplete or out-of-frame selections.
- `pointer_control.py`: maps projection coordinates to desktop coordinates, applies exponential smoothing and a movement dead zone, and disarms on tracking loss or backend failure.
- `pointer.py`: provides the Windows `user32` adapter for reading primary-display dimensions and moving the pointer.
- `main.py`: parses CLI options and coordinates startup, frame processing, calibration input, pointer activation, emergency stop, and shutdown.

## 4. Coordinate systems
MediaPipe returns normalized coordinates in the range 0 to 1. Convert them to camera-frame pixels using the exact frame width and height before applying calibration. The preview frame is mirrored before detection, so calibration points must be captured in that same mirrored coordinate space.

Calibration corner order is top-left, top-right, bottom-right, bottom-left as seen in the mirrored camera preview. The destination rectangle uses pixel coordinates from (0, 0) to (width - 1, height - 1). Keep normalized camera coordinates, camera pixels, and projection pixels distinct.

The calibration transform is a planar homography. Points outside the calibrated quadrilateral are allowed to map outside the output rectangle; callers must decide whether to reject or clamp them. Do not silently clamp in the math utility.

## 5. Interactive calibration
Press C to start. Click the four visible projection-surface corners in the camera preview, in top-left, top-right, bottom-right, bottom-left order. The preview shows numbered markers and the next expected corner. Press Enter to calculate the transform, R to restart, or Esc to cancel. Once calibrated, the preview shows the mapped fingertip coordinate and its relative position in a virtual output rectangle.

The status header is rendered outside the camera image so it does not change camera-pixel click coordinates or hide the image's top edge. The virtual output defaults to 1280 x 720 and can be configured with `--projection-width` and `--projection-height`.

Calibration is held in memory for the current application session only. It is not persisted. After calibration, ensure the index fingertip is visible and press P in the focused preview window to enable pointer movement. Press Space for an immediate software stop. Pointer movement also disarms automatically when tracking is lost, calibration is restarted, or the application exits. After tracking recovers, press P again; activation is rejected while no fingertip is available. Restart clears the four selected corners and transform, so select all four corners and press Enter again before re-enabling the pointer.

Calibration requires exactly four finite, distinct points forming a convex, non-degenerate quadrilateral. A valid convex quadrilateral can still be ordered incorrectly, so the interactive workflow guides the user through corner selection in sequence. Camera movement after calibration invalidates the transform; restart calibration if the camera moves.

## 6. Hand tracking
Use the maintained MediaPipe Tasks Hand Landmarker API, not the removed legacy `mp.solutions.hands` API. The Hand Landmarker returns 21 hand landmarks; index fingertip is landmark 8.

The model is a separate `.task` asset. It is downloaded explicitly by `scripts/download_model.ps1`, pinned to a versioned Google Cloud Storage URL, and checked against a SHA-256 digest. It is not committed to Git and is never silently downloaded at application startup.

OpenCV supplies camera capture and the desktop preview. Convert camera frames from BGR to RGB before passing them to MediaPipe. Use VIDEO mode for temporal tracking and monotonically increasing timestamps.

## 7. Pointer movement and interaction safety
Pointer movement is supported on Windows only and targets the primary display. It remains disabled at startup. The user must complete calibration and press P in the focused preview window to arm movement. Space disables movement; tracking loss, calibration restart, backend failure, and application shutdown also disarm it. The controller clamps mapped coordinates to desktop bounds, applies exponential smoothing, and ignores movements smaller than the configured dead zone.

This phase does not generate clicks or keystrokes and does not support selecting a secondary monitor. Click and drag gestures require a separate future phase with explicit state transitions and release guarantees.

## 8. Privacy and security
- Camera frames are processed locally and are not recorded or uploaded by WallTouch by default.
- Do not add application-level analytics or telemetry.
- MediaPipe SDK metrics are a separate third-party consideration. Review available controls and disclose the outcome before release.
- Do not capture desktop input until the user enables the pointer phase.
- Keep configuration and logs free of personal image data.

## 9. Performance
The owner observed approximately 15-25 FPS during initial webcam testing. Measure sustained frame rate and end-to-end interaction latency on target hardware before optimization. Prefer a stable and understandable pipeline over premature concurrency or GPU-specific complexity.
