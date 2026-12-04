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
- [x] Handle unavailable cameras, missing model files, and tracking loss gracefully.
- [x] Release the camera and detector on normal shutdown and camera startup failure.
- [x] Add unit tests for camera errors, landmark extraction, and preview rendering.
- [x] Add an explicit, checksum-verified model download script.

### Hardware verification

- [x] Confirm the webcam opens on the owner's Windows computer.
- [x] Confirm fingertip marker follows the index finger.
- [x] Confirm tracking recovers after the hand leaves the frame.
- [x] Confirm clean shutdown and camera release.
- [ ] Measure performance under multiple lighting conditions.

**Observed performance:** approximately 15-25 FPS during initial webcam testing. This is an initial observation, not a sustained benchmark.

**Exit criteria:** the owner can move a hand through the camera view and observe a stable fingertip marker without frequent false detections or crashes.

## Phase 2 - Projection calibration

### Coordinate mathematics

- [x] Validate exactly four finite, distinct corners.
- [x] Reject non-convex, degenerate, or too-small quadrilaterals.
- [x] Calculate camera-to-projection homography.
- [x] Map points and test corner and interior coordinates.

### Interactive workflow

- [x] Guide selection of four visible surface corners in the required order.
- [x] Draw numbered corner markers and the selected quadrilateral.
- [x] Show the mapped fingertip coordinate and relative position in a virtual output preview.
- [x] Add restart and cancel controls.
- [x] Keep calibration in memory only; no persistence.

### Hardware verification

- [x] Confirm the owner can select all four corners and complete calibration.
- [x] Confirm calibration restart clears the previous selections and allows a fresh calibration.
- [x] Confirm the calibrated mapping works during pointer use.
- [ ] Record quantitative mapping accuracy across the full projected surface.

**Exit criteria:** the owner can calibrate the projected surface, restart calibration, and use the mapping consistently in the tested setup. Quantitative accuracy measurement remains a later reliability task.

## Phase 3 - Safe pointer movement

### Implementation

- [x] Convert calibrated fingertip coordinates to Windows primary-display coordinates.
- [x] Clamp pointer coordinates to desktop bounds.
- [x] Add configurable exponential smoothing and a movement dead zone.
- [x] Keep pointer movement disabled until the user presses P after calibration.
- [x] Add Space emergency stop.
- [x] Pause movement during temporary tracking loss without disarming the pointer; resume automatically when the fingertip returns.
- [x] Disarm on calibration restart, backend failure, and application shutdown.
- [x] Add automated tests for mapping, clamping, smoothing, dead-zone behavior, activation preconditions, and tracking-loss recovery.

### Hardware verification

- [x] Confirm pointer movement follows the calibrated projected surface in the owner's setup.
- [x] Confirm P enables pointer movement only after calibration and with a visible fingertip.
- [x] Confirm Space stops movement.
- [x] Confirm tracking loss pauses movement and tracking recovery resumes it without another P press.
- [x] Confirm calibration restart and reactivation work.
- [ ] Measure end-to-end latency and pointer jitter quantitatively.

**Owner verification:** the owner reports that calibration, restart, pointer activation, and automatic recovery are working correctly on the test setup. Quantitative latency and jitter measurements have not been recorded.

**Exit criteria:** met for the current Phase 3 scope on the owner's tested setup. Quantitative performance measurement remains part of Phase 5 reliability work.

## Phase 4 - Touch gestures

Phase 4 is deliberately incremental. The first deliverable is a reliable pinch-to-click interaction, not a complete gesture vocabulary.

### Step 4.1 - Gesture signal and state machine

- [x] Extend hand observations to expose thumb tip, index fingertip, and hand-relative scale while retaining the existing fingertip tracking interface.
- [x] Calculate normalized thumb-index distance using wrist-to-middle-MCP scale.
- [x] Implement a pure, testable pinch state machine with separate engage and release thresholds (hysteresis).
- [x] Require a stable pinch before emitting one click intent and a stable release before another intent can occur.
- [x] Provide an explicit disabled input and tracking-loss reset that requires a stable release before re-arming.
- [x] Add automated tests for noise, invalid inputs, tracking loss, disabled state, and repeated-click prevention.
- [x] Integrate the gesture state machine into the live application and gate it on explicit pointer activation.
- [ ] Validate pinch thresholds and false-positive behavior across varied real camera samples.

The current normalized thresholds (engage 0.35, release 0.55) and frame counts (3 to engage, 2 to release) are provisional defaults, not hardware-validated sensitivity settings. Press G only after P to arm pinch clicks; Space disarms both pointer and click input. The detector requires a stable release after being armed or after tracking loss.

### Step 4.2 - Safe click integration

- [x] Extend the Windows pointer adapter with explicit left-button down and up operations using checked Windows `SendInput` calls.
- [x] Attempt button release on tracking loss, Space, calibration restart, backend failure, and application shutdown whenever a press may remain active.
- [x] Generate one click per completed pinch cycle; do not generate repeated clicks while the fingers remain pinched.
- [x] Show click arming and pinch readiness state in the preview.
- [x] Verify basic pinch-to-click behavior on the owner's Windows setup (owner-reported successful test, 2026-12-03).

### Step 4.3 - Drag (gated)

- [ ] Define a separate deliberate drag interaction only after pinch-to-click is reliable.
- [ ] Guarantee release on every cancellation and failure path.
- [ ] Test accidental drag prevention and recovery.

**Explicitly excluded from the first Phase 4 increment:** right-click, double-click, multi-hand gestures, system shortcuts, gesture customization UI, and drag until click reliability is demonstrated.

**Owner verification (2026-12-03):** the owner reports that pinch-to-click worked on the Windows setup. The detailed HW-40 to HW-48 regression cases have not been individually recorded, and threshold/false-positive characterization remains outstanding. Do not treat the single confirmation as evidence that all lighting, tracking-loss, and emergency-stop edge cases have been exhaustively tested.

**Exit criteria:** basic pinch-to-click is owner-verified. Broader reliability characterization remains in Phase 5; drag stays gated until the interaction has passed the full regression checklist.

## Phase 5 - Reliability and release

- [ ] Complete and record the Phase 4 HW-40 to HW-48 pinch-click regression checklist.
- [ ] Validate pinch thresholds and false-positive behavior across real camera samples and different lighting conditions.
- [ ] Test different lighting and projection conditions.
- [x] Add rolling in-memory FPS and fingertip-variation diagnostics to the live preview.
- [x] Add a three-sample median filter before pointer smoothing to reject isolated landmark spikes.
- [x] Hold the pointer position while a pinch is being engaged or held, then resume from preserved filter history.
- [x] Add a nine-point calibration accuracy capture workflow with robust sample aggregation and error reporting.
- [x] Hardware-validate pointer stability, pinch hold behavior, and lighting sensitivity (owner-reported pass for HW-55 to HW-59, 2026-12-04).
- [ ] Measure sustained FPS across lighting conditions, pointer latency, and stationary-point jitter.
- [ ] Run and record the nine-point calibration accuracy check on the owner's hardware.
- [ ] Test camera placement and viewing angles.
- [ ] Document supported hardware and known limitations.
- [ ] Package the application for the supported Windows environment.
- [ ] Complete security, privacy, usability, and recovery checks.

**Stabilization note:** the owner reported HW-55 to HW-59 passed on 2026-12-04. The median filter reduces isolated one-frame landmark spikes; the existing exponential smoothing and a 4-pixel default desktop dead zone further suppress small movement. Pointer movement pauses during pinch engagement and pinch hold. This is qualitative owner-reported hardware verification; no numeric jitter or latency readings were supplied. These changes do not correct landmark loss or systematic tracking drift caused by poor lighting.

**Next focus:** run and record the nine-point calibration-accuracy check on the owner's hardware, then use the baseline results to decide whether any calibration or pointer tuning is justified. Keep sensitivity adjustment deferred until default pointer behaviour is quantitatively characterized.

**Exit criteria:** a reproducible release can be installed and used without a development environment.

## Change control

Any feature that does not support the current phase's exit criteria should be deferred. Update this roadmap when scope or evidence changes.
