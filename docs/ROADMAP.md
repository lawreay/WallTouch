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
- [ ] Open a webcam reliably, with configurable device index.
- [ ] Display a live preview.
- [ ] Detect one hand.
- [ ] Track the index fingertip landmark.
- [ ] Display landmark position and tracking confidence/status.
- [ ] Handle unavailable cameras and tracking loss.
- [ ] Release the camera and close the application cleanly.

**Exit criteria:** the owner can move a hand through the camera view and observe a stable fingertip marker without frequent false detections or crashes.

**Explicitly excluded:** projection calibration, OS mouse movement, clicks, dragging, and gesture commands.

## Phase 2 - Projection calibration
- [ ] Define a calibration workflow for the four projected corners.
- [ ] Validate corner order and reject invalid quadrilaterals.
- [ ] Calculate the camera-to-projection homography.
- [ ] Visualize the calibrated region and mapped fingertip.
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
