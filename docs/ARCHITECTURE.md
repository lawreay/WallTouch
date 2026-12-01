# WallTouch Architecture

## 1. Architecture approach
WallTouch is a local Python desktop application. Camera capture, hand tracking, preview rendering, coordinate transformation, interaction decisions, and operating-system input remain separate responsibilities. Do not introduce a plugin system, service architecture, database, or cloud dependency for this use case.

## 2. Current Phase 1 pipeline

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
RGB conversion
  |
  v
MediaPipe Tasks Hand Landmarker (VIDEO mode)
  |
  v
Index fingertip landmark (index 8)
  |
  v
Diagnostic OpenCV preview
```

The app uses MediaPipe VIDEO mode and supplies monotonically increasing millisecond timestamps for frames. It processes one hand and displays the first detected hand's index fingertip.

## 3. Current module responsibilities

- `camera.py`: opens, reads from, and releases the webcam.
- `tracking.py`: converts BGR frames to RGB, runs MediaPipe Tasks, and extracts the normalized index fingertip.
- `visualization.py`: draws fingertip position, coordinates, tracking status, and FPS.
- `main.py`: parses CLI options and coordinates startup, frame processing, and shutdown.

Do not create empty modules for future phases.

## 4. Coordinate systems
The Phase 1 preview uses normalized MediaPipe coordinates in the range 0 to 1 and converts them to preview pixels for drawing. Frames are mirrored before detection and display, so the preview and reported X coordinate use the same mirrored coordinate space.

When calibration is introduced, camera pixels, normalized camera coordinates, and projected display coordinates must be kept distinct. Coordinate transforms should be explicit and tested with known points.

## 5. Hand tracking
Use the maintained MediaPipe Tasks Hand Landmarker API, not the removed legacy `mp.solutions.hands` API. The Hand Landmarker returns 21 hand landmarks; index fingertip is landmark 8.

The model is a separate `.task` asset. It is downloaded explicitly by `scripts/download_model.ps1`, pinned to a versioned Google Cloud Storage URL, and checked against a SHA-256 digest. It is not committed to Git and is never silently downloaded at application startup.

OpenCV supplies camera capture and the desktop preview. Convert camera frames from BGR to RGB before passing them to MediaPipe. Use VIDEO mode for temporal tracking across frames and monotonically increasing timestamps.

## 6. Future calibration
The projected region is expected to be a quadrilateral in the camera image. Four ordered corner correspondences can be used to calculate a planar homography mapping points from the camera image to a rectangular projection coordinate space.

Calibration must validate exactly four points, consistent corner order, no duplicate or nearly collinear points, a non-degenerate quadrilateral, and mapping behavior at corners and interior test points. Camera movement after calibration invalidates calibration.

## 7. Future interaction safety
Desktop input is a separate capability and must remain disabled until explicitly enabled by the user. Include a clear stop control. Tracking loss must not leave a mouse button held down. Gesture recognition must use thresholds, dwell/debounce rules, and state transitions to avoid accidental clicks.

## 8. Privacy and security
- Camera frames are processed locally and are not recorded or uploaded by WallTouch by default.
- Do not add application-level analytics or telemetry.
- MediaPipe SDK metrics are a separate third-party consideration. Review available controls and disclose the outcome before release.
- Do not capture desktop input until the user enables the pointer phase.
- Keep configuration and logs free of personal image data.

## 9. Performance
Measure frame rate and end-to-end interaction latency on the target hardware before optimization. Prefer a stable and understandable pipeline over premature concurrency or GPU-specific complexity.
