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
  +--> HandObservation (thumb tip, index tip, hand scale)
          |
          +--> Calibration homography --> Mapped projection coordinate
          |                                  |
          |                                  v
          |                           Safety-gated pointer controller
          |                                  |
          |                                  v
          |                           Windows desktop pointer
          |
          +--> Normalized pinch distance --> PinchClickDetector
                                               |
                                               v
                                      G-gated click intent --> MouseClickController --> checked Windows SendInput
                                      D-gated pinch hold --> MouseDragController --> checked Windows SendInput
```

The application processes one hand. The detector runs locally. Gesture recognition consumes a small immutable observation and produces intent; it must not call Windows APIs directly.

## 3. Module responsibilities

- `camera.py`: opens, reads from, and releases the webcam.
- `tracking.py`: converts BGR frames to RGB, runs MediaPipe Tasks, and extracts the hand observation. `detect()` preserves the index-fingertip interface; `detect_hand()` returns the full observation.
- `visualization.py`: draws the live camera view, fingertip marker, calibration and mapped-output diagnostics, plus a compact status header for tracking, pointer/click state, calibration guidance, controls, and performance metrics. The preview remains an OpenCV window; it does not add a separate GUI framework.
- `information.py`: provides static About & Credits, Licence & Copyright, and Terms & Conditions pages and renders the in-preview information panel. It performs no file or network I/O.
- `performance.py`: calculates rolling frame rate and mapped fingertip RMS variation in memory; it performs no file or network I/O.
- `calibration.py`: validates four ordered camera-frame corners, builds a perspective homography, and maps camera pixels into projection coordinates.
- `calibration_ui.py`: manages four-corner selection, restart, and cancel.
- `calibration_accuracy.py`: manages the optional nine-point calibration accuracy check, robust sample aggregation, and per-point/aggregate error calculations without file or network I/O.
- `pointer_control.py`: maps projection coordinates to desktop coordinates, applies smoothing/dead-zone behavior, and pauses movement during temporary tracking loss without disarming. It also applies a three-sample coordinate median before exponential smoothing to reject isolated landmark spikes, and can hold the last cursor position during pinch engagement/hold without discarding filter history.
- `pointer.py`: provides the Windows `user32` adapter for pointer movement and checked primary mouse-button down/up operations using `SendInput`.
- `gestures.py`: contains `PinchClickDetector`, a pure state machine shared by click and drag modes. It must not import OpenCV, MediaPipe, or Windows APIs.
- `drag_control.py`: contains `MouseDragController`, which owns a left-button hold across frames, retries failed releases, and blocks new presses while release is pending.
- `main.py`: coordinates startup, frame processing, calibration, pointer activation, separately gated gesture activation, stop, and shutdown.

Keep gesture math and state transitions independently unit-testable. Keep OS input behind a small backend protocol so tests can use a fake backend.

## 4. Coordinate systems

MediaPipe returns normalized coordinates in the range 0 to 1. Convert them to camera-frame pixels using the exact frame width and height before applying calibration. The preview frame is mirrored before detection, so calibration points must be captured in that same mirrored coordinate space.

Calibration corner order is top-left, top-right, bottom-right, bottom-left as seen in the mirrored camera preview. The destination rectangle uses pixel coordinates from (0, 0) to (width - 1, height - 1). Keep normalized camera coordinates, camera pixels, and projection pixels distinct.

The calibration transform is a planar homography. Points outside the calibrated quadrilateral may map outside the output rectangle. The application loop rejects any mapped point outside the inclusive output rectangle before both pointer movement and pinch recognition. An out-of-bounds frame is treated like tracking loss, which pauses movement and resets the pinch detector so a held pinch cannot trigger on re-entry. The pointer controller retains desktop clamping as a final defensive bound, not as permission to interact outside the calibrated surface.

## 5. Calibration and pointer safety

Press C to start calibration. Click the four visible projection-surface corners in top-left, top-right, bottom-right, bottom-left order. Press Enter to calculate the transform, R to restart, or Esc to cancel. Calibration is held in memory for the current application session only.

After calibration, show the index fingertip and press P in the focused preview window to arm pointer movement. Space disables movement. During temporary tracking loss, movement pauses while the pointer remains armed and resumes automatically when the fingertip returns. Calibration restart, backend failure, and application shutdown disarm movement.

Camera movement after calibration invalidates the transform; recalibrate if the camera moves. Pointer movement targets the Windows primary display only.

## 6. Hand tracking and gesture inputs

Use the maintained MediaPipe Tasks Hand Landmarker API, not the removed legacy `mp.solutions.hands` API. The hand model returns 21 landmarks. The index fingertip is landmark 8, thumb tip is landmark 4, wrist is landmark 0, and middle-finger MCP is landmark 9.

`HandObservation` contains immutable normalized thumb and index fingertip coordinates, the wrist-to-middle-MCP distance (`hand_scale`), and the normalized thumb-index distance. The normalized pinch distance is:

```text
sqrt((thumb.x - index.x)^2 + (thumb.y - index.y)^2) / hand_scale
```

A degenerate or non-finite hand scale is rejected. The original `HandTracker.detect()` and `extract_index_fingertip()` interfaces remain available and still return the index fingertip.

## 7. Phase 4 gesture state machine

`PinchClickDetector` in `gestures.py` is pure Python and has no camera or operating-system dependencies. Its current provisional defaults are:

- Engage when normalized pinch distance is at most 0.35 for 3 consecutive frames.
- Release when normalized pinch distance is at least 0.55 for 2 consecutive frames.
- Distances between the two thresholds preserve the current latched state (hysteresis).
- Emit one click intent when the stable pinch engages. Do not emit again until a stable release has occurred.
- Tracking loss or disarm cancels the current gesture and requires a stable release before another pinch can trigger.

These are starting values, not validated sensitivity settings. Tune them using real camera samples before treating the click experience as reliable or considering drag.

The live application updates the detector from the same hand observation used for pointer movement. Press P to arm pointer movement, then G to separately arm pinch clicks. Space, calibration restart, application shutdown, tracking loss, and pointer/click errors reset the detector. A stable release is required after reset before a new pinch can trigger.

`MouseClickController` sends a left-button down followed by an up in a `finally` path. The Windows backend uses `SendInput` and raises `PointerError` unless Windows accepts exactly one event. If release fails, it retains a pending-release flag so later stop/shutdown paths can retry. It does not hold the button across frames. Automated fake-backend tests cover normal click, press failure, release failure, retry, and no-op release.

Pinch-to-drag is implemented as a separate, opt-in mode using the same stable pinch detector. `D` and `G` are mutually exclusive; drag does not suppress pointer movement while pinched. The runtime shortcut is hard-locked by `DRAG_MODE_HARDWARE_GATE_PASSED = False` until HW-40 through HW-48 pass on the owner's actual camera/projector setup. Drag is disabled after every stop and is never restored automatically. Right-click, double-click, multi-hand gestures, shortcuts, and user-configurable gesture mapping are out of scope for the first Phase 4 increment.

## 8. Pointer stabilization

The pointer controller maps calibrated coordinates to desktop pixels, applies a three-sample median independently to X and Y, then applies the existing exponential smoother and movement dead zone. The median is intended to reject isolated one-frame landmark spikes; it adds a small amount of temporal filtering and is not a substitute for stable hand detection. The default desktop dead zone is 4 pixels.

While pinch engagement is being confirmed or a pinch is held, the main loop suspends pointer updates. If tracking is lost during a pinch, suppression remains active while the detector awaits a stable finger release, so a still-held pinch cannot move the cursor when tracking returns. The last cursor position and filter history are retained during suppression. Pointer movement resumes only after the pinch state clears or the required release is observed. This is a cursor hold, not a drag operation.

Filtering cannot recover missing landmarks or eliminate systematic drift caused by poor lighting, motion blur, occlusion, or camera exposure changes. The raw mapped fingertip jitter diagnostic remains useful for identifying those upstream tracking problems. The owner reported successful physical checks HW-55 to HW-59 on 2026-12-04. This qualitative result does not establish numeric accuracy or latency and does not justify changing thresholds without measurements.

## 9. Calibration accuracy measurement

After a valid homography is active, the optional accuracy session captures the raw mapped fingertip position at a 3×3 grid of reference locations (10%, 50%, and 90% on each axis). The user physically marks those positions on the projected surface and captures each one with Enter. Each capture uses the coordinate-wise median of up to 30 recent mapped samples and requires at least 15. It reports per-target expected/measured coordinates, Euclidean error, and sample spread, then mean, RMS, and maximum error for the nine targets. The measurement is taken before pointer smoothing and dead-zone filtering. It therefore characterizes the calibration mapping plus landmark/placement noise, not end-to-end cursor accuracy. The session is opt-in with V, cancels with Esc, and keeps results in memory/console output only.

## 10. Privacy and security

- Camera frames are processed locally and are not recorded or uploaded by WallTouch by default.
- Do not add application-level analytics or telemetry.
- MediaPipe SDK metrics are a separate third-party consideration. Review available controls and disclose the outcome before release.
- Do not generate pointer or button actions until the user explicitly enables interaction.
- Keep configuration and logs free of personal image data.

## 11. Performance

The preview displays rolling frame rate and fingertip variation over the latest 30 samples. Fingertip variation is the RMS radial deviation from the mapped-point centroid and is meaningful only while the user holds the fingertip stationary. Tracking loss clears the position samples. Metrics remain in memory and are not persisted.

The displayed frame rate is a processing-loop estimate, not end-to-end pointer latency. The owner observed approximately 15-25 FPS during initial webcam testing; this is not a sustained benchmark. Measure sustained frame rate, end-to-end pointer latency, stationary-point jitter, and calibration accuracy on target hardware before optimization. Prefer a stable and understandable pipeline over premature concurrency or GPU-specific complexity.
