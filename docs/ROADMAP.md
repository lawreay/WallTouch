# WallTouch Roadmap

This roadmap is the delivery plan. Work should proceed in order, and later phases must not be pulled into the current milestone without an explicit scope decision.

## Phase 0 - Project foundation
- [x] Create the GitHub repository.
- [x] Add project brief and development documentation.
- [x] Add Python project configuration and pinned dependency strategy.
- [x] Add a minimal test and lint workflow.
- [x] Add Windows setup instructions and runtime dependency smoke tests.

**Exit criteria:** a new developer can create a Python 3.11 virtual environment, install the pinned dependencies, and run automated checks.

## Phase 1 - Webcam and hand tracking

### Implementation
- [x] Open a webcam with configurable device index and requested resolution.
- [x] Display a live mirrored preview.
- [x] Detect one hand using MediaPipe Tasks.
- [x] Track the index fingertip landmark.
- [x] Display normalized fingertip coordinates, FPS, and tracking status.
- [x] Handle unavailable cameras, missing model files, and tracking loss.
- [x] Release the camera and detector on normal shutdown and camera startup failure.
- [x] Add unit tests for camera errors, landmark extraction, and preview rendering.
- [x] Add an explicit, checksum-verified model download script.

### Hardware verification
- [x] Confirm the webcam opens on the owner's Windows computer.
- [x] Confirm fingertip marker follows the index finger.
- [x] Confirm tracking recovers after the hand leaves the frame.
- [x] Confirm clean shutdown and camera release.
- [ ] Test and record performance under multiple lighting conditions.

**Observed performance:** approximately 15-25 FPS during initial webcam testing. This is an initial observation, not a sustained benchmark.

**Exit criteria:** the owner can move a hand through the camera view and observe a stable fingertip marker without frequent false detections or crashes.

**Explicitly excluded:** projection calibration, OS mouse movement, clicks, dragging, and gesture commands.

## Phase 2 - Projection calibration

### Coordinate mathematics
- [x] Validate exactly four finite, distinct corners.
- [x] Reject non-convex, degenerate, or too-small quadrilaterals.
- [x] Calculate camera-to-projection homography.
- [x] Map points and test corner and interior coordinates.

### Calibration workflow
- [ ] Guide the user through selecting the four projected corners in order.
- [ ] Visualize the calibrated region and mapped fingertip.
- [ ] Validate the workflow against a physical projector and camera placement.
- [ ] Persist calibration only after the format and device assumptions are tested.

**Exit criteria:** fingertip coordinates map consistently to the projected rectangle from the intended camera position.

## Phase 3 - Pointer movement
- [ ] Convert calibrated fingertip coordinates to desktop coordinates.
- [ ] Add configurable smoothing and dead-zone behavior.
- [ ] Add an explicit enable/disable control and emergency stop.
- [ ] Measure latency and pointer jitter.

**Exit criteria:** pointer movement is usable and can be stopped immediately.

## Phase 4 - Touch gestures
- [ ] Define a deliberate pinch-to-click gesture.
- [ ] Add click debounce and release behavior.
- [ ] Add drag behavior only after click reliability is demonstrated.
- [ ] Prevent accidental repeated clicks.
- [ ] Provide clear interaction state feedback.

**Exit criteria:** clicks and drags are intentional and repeatable during physical testing.

## Phase 5 - Reliability and release
- [ ] Test different lighting and projection conditions.
- [ ] Test camera placement and viewing angles.
- [ ] Document supported hardware and known limitations.
- [ ] Package the application for the supported Windows environment.
- [ ] Complete security, privacy, usability, and recovery checks.

**Exit criteria:** a reproducible release can be installed and used without a development environment.

## Change control
Any feature that does not support the current phase's exit criteria should be deferred. Update this roadmap when scope or evidence changes.
