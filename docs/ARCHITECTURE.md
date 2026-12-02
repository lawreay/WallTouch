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
  v
Calibration transform (camera pixels -> projection pixels)
  |
  v
Diagnostic preview
```

The app uses MediaPipe VIDEO mode and supplies monotonically increasing millisecond timestamps for frames. It processes one hand and displays the first detected hand's index fingertip.

## 3. Module responsibilities

- `camera.py`: opens, reads from, and releases the webcam.
- `tracking.py`: converts BGR frames to RGB, runs MediaPipe Tasks, and extracts the normalized index fingertip.
- `visualization.py`: draws fingertip position, coordinates, tracking status, and FPS.
- `calibration.py`: validates four ordered camera-frame corners, builds a perspective homography, and maps camera pixel points into projection coordinates.
- `main.py`: parses CLI options and coordinates startup, frame processing, and shutdown.

## 4. Coordinate systems
MediaPipe returns normalized coordinates in the range 0 to 1. Convert them to camera-frame pixels using the exact frame width and height before applying calibration. The preview frame is mirrored before detection, so calibration points must be captured in that same mirrored coordinate space.

Calibration corner order is top-left, top-right, bottom-right, bottom-left as seen in the mirrored camera preview. The destination rectangle uses pixel coordinates from (0, 0) to (width - 1, height - 1). Keep normalized camera coordinates, camera pixels, and projection pixels distinct.

The calibration transform is a planar homography. Points outside the calibrated quadrilateral are allowed to map outside the output rectangle; callers must decide whether to reject or clamp them. Do not silently clamp in the math utility.

## 5. Calibration validation
Calibration requires exactly four finite, distinct points forming a convex, non-degenerate quadrilateral. The points must be supplied in consistent top-left, top-right, bottom-right, bottom-left order. A valid convex quadrilateral can still be ordered incorrectly, so the interactive workflow must guide the user through corner selection in sequence.

Camera movement after calibration invalidates the transform. Do not persist calibration until camera identity, frame resolution, mirroring, and format assumptions are tested.

## 6. Hand tracking
Use the maintained MediaPipe Tasks Hand Landmarker API, not the removed legacy `mp.solutions.hands` API. The Hand Landmarker returns 21 hand landmarks; index fingertip is landmark 8.

The model is a separate `.task` asset. It is downloaded explicitly by `scripts/download_model.ps1`, pinned to a versioned Google Cloud Storage URL, and checked against a SHA-256 digest. It is not committed to Git and is never silently downloaded at application startup.

OpenCV supplies camera capture and the desktop preview. Convert camera frames from BGR to RGB before passing them to MediaPipe. Use VIDEO mode for temporal tracking and monotonically increasing timestamps.

## 7. Future interaction safety
Desktop input is a separate capability and must remain disabled until explicitly enabled by the user. Include a clear stop control. Tracking loss must not leave a mouse button held down. Gesture recognition must use thresholds, dwell/debounce rules, and state transitions to avoid accidental clicks.

## 8. Privacy and security
- Camera frames are processed locally and are not recorded or uploaded by WallTouch by default.
- Do not add application-level analytics or telemetry.
- MediaPipe SDK metrics are a separate third-party consideration. Review available controls and disclose the outcome before release.
- Do not capture desktop input until the user enables the pointer phase.
- Keep configuration and logs free of personal image data.

## 9. Performance
The owner observed approximately 15-25 FPS during initial webcam testing. Measure sustained frame rate and end-to-end interaction latency on target hardware before optimization. Prefer a stable and understandable pipeline over premature concurrency or GPU-specific complexity.
