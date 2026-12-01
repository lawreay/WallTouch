# WallTouch Architecture

## 1. Architecture approach
Start with a small, local Python application. Keep camera capture, hand tracking, coordinate transformation, interaction decisions, and operating-system input separate. Do not introduce a plugin system, service architecture, database, or cloud dependency for this use case.

The architecture will evolve as the project proves each phase. Avoid implementing abstractions before there is a real second use case.

## 2. Processing pipeline

```text
Webcam
  |
  v
Frame Capture
  |
  v
Hand Landmark Detection
  |
  v
Landmark Selection (index fingertip)
  |
  v
[Phase 2] Projection Coordinate Mapping
  |
  v
[Phase 3] Pointer Smoothing and Safety Gate
  |
  v
[Phase 3+] Operating-System Pointer Adapter
```

Phase 1 implements only the webcam, landmark detection, fingertip selection, and diagnostic preview.

## 3. Proposed module boundaries
The exact filenames may change during implementation, but responsibilities should remain distinct:

- **camera:** opens, reads from, and releases the webcam.
- **tracking:** runs hand landmark detection and returns normalized landmark data.
- **models:** small data structures for points, frames, and tracking state.
- **visualization:** draws landmarks, status, and diagnostic information.
- **application:** coordinates startup, frame processing, shutdown, and error handling.
- **calibration (future):** validates calibration points and maps camera coordinates to projection coordinates.
- **pointer (future):** contains the controlled operating-system pointer adapter.

Do not create empty modules for future phases. Add them when implementation begins.

## 4. Coordinate systems
At least three coordinate spaces will eventually exist:
1. Camera frame pixels.
2. Normalized camera coordinates, typically in the range 0 to 1.
3. Desktop or projected display coordinates.

The system must document whether camera frames are mirrored for display. A mirrored preview must not silently invert pointer coordinates. Coordinate transforms should be explicit and tested with known points.

## 5. Hand tracking
Use the maintained MediaPipe Tasks Hand Landmarker API, not the removed legacy `mp.solutions.hands` API. The Hand Landmarker returns 21 hand landmarks; index fingertip is landmark 8.

MediaPipe Tasks requires a separate `.task` model asset. The Phase 1 implementation must document its source, version, and local path, and handle a missing asset with a clear setup message. Do not silently download model files at application startup.

OpenCV supplies camera capture and the desktop preview. Convert camera frames from BGR to RGB before passing them to MediaPipe. Keep the detector and camera lifecycle explicit so they can be tested independently.

## 6. Calibration strategy (future)
The projected region is expected to be a quadrilateral in the camera image. Four ordered corner correspondences can be used to calculate a planar homography mapping points from the camera image to a rectangular projection coordinate space.

Calibration must validate:
- Exactly four points.
- Consistent corner order.
- No duplicate or nearly collinear points.
- A non-degenerate quadrilateral.
- Mapping behavior at corners and interior test points.

Camera movement after calibration invalidates the calibration and should require recalibration.

## 7. Interaction safety (future)
Desktop input is a separate capability and must remain disabled until explicitly enabled by the user. Include a clear stop control. Tracking loss must not leave a mouse button held down. Gesture recognition must use thresholds, dwell/debounce rules, and state transitions to avoid accidental clicks.

## 8. Privacy and security
- Camera frames are processed locally and are not recorded or uploaded by WallTouch by default.
- Do not add application-level analytics or telemetry.
- **Third-party SDK consideration:** Google's MediaPipe privacy notice states that MediaPipe Tasks APIs send performance and usage metrics. This is separate from input image data, which is processed on-device. Review available SDK controls and disclose the result before release.
- Do not capture desktop input until the user enables the pointer phase.
- Keep configuration and logs free of personal image data.

## 9. Performance
Measure frame rate and end-to-end interaction latency on the target hardware before optimization. Prefer a stable and understandable pipeline over premature concurrency or GPU-specific complexity.
