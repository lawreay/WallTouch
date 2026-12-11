# Development Guide

## Supported development target
- Windows 10 or Windows 11, 64-bit.
- Python 3.11.
- A working webcam and projector for physical interaction tests.
- Git.

Other operating systems may work later, but are not part of the initial support commitment.

## Environment setup

Run these commands from the repository root in PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

## Model asset

MediaPipe Tasks requires a separate Hand Landmarker `.task` model. Download it explicitly:

```powershell
.\scripts\download_model.ps1
```

The script downloads Google's version-pinned float16 model into `models/hand_landmarker.task` and verifies its SHA-256 checksum. The model is excluded from Git and is never downloaded silently at startup.

## Run the application

```powershell
python -m walltouch.main
```

Optional arguments include `--camera-index`, `--width`, `--height`, `--projection-width`, `--projection-height`, `--pointer-smoothing`, `--pointer-dead-zone`, and `--model`. Run `python -m walltouch.main --help` for current defaults.

## Current interaction controls

1. Press C to begin calibration.
2. Click the projected surface corners in top-left, top-right, bottom-right, bottom-left order.
3. Press Enter to complete calibration.
4. Press P with a visible fingertip to arm pointer movement.
5. Press G to separately arm pinch-to-click. Keep the thumb and index finger apart until the preview no longer says "release fingers to re-arm".
6. Press G again to disarm pinch clicks.
7. Press H to toggle the palm brake (enabled by default). When enabled, hold an open palm steadily for about one second to disarm pointer movement and pinch clicks. Press Space while the preview is focused or Ctrl+Shift+F12 from another ordinary application for keyboard emergency stops; these remain active when the palm brake is OFF.
8. If tracking is temporarily lost, movement pauses while the pointer remains armed; movement resumes automatically when the fingertip returns.
9. Press R to clear calibration and restart corner selection. Complete all four corners and press Enter again before re-enabling the pointer.
10. Press V after calibration to start the nine-point accuracy check. Pointer movement activates automatically and remains active while you place your fingertip on each physical 3×3 reference mark. Pinch clicks stay disabled during the check. Press Enter to capture each target; Space stops pointer movement; Esc cancels the check while leaving pointer movement active.
11. Press Q to quit. Esc cancels an in-progress calibration or accuracy check, or quits when neither is active.

The global Ctrl+Shift+F12 emergency stop is Windows-only, works without preview focus, and is polled by the application loop. It cannot respond while that loop is blocked, the process is suspended, or Windows is showing a secure desktop. If the Windows keyboard API cannot initialize, WallTouch logs a warning and the focused-preview Space control remains available. The open-palm stop requires a stable five-finger detection followed by a one-second hold; tracking loss cancels the hold, and a stable closed-hand release is required before it can trigger again. If H re-enables the brake while an open palm is already visible, the state machine waits for a stable closed-hand release before accepting a fresh hold.

Calibration is not persisted between application runs. Pointer movement maps to the Windows primary display. Pinch clicks are separately gated by G and generate one left click after a stable pinch. The detector requires a stable finger release after activation or tracking loss. No keystrokes are generated.

## Phase 4 implementation status

The first Phase 4 increment added:

- `HandObservation` in `tracking.py`, containing thumb tip, index tip, hand scale, and normalized pinch distance.
- `HandTracker.detect_hand()` for full observations. The existing `detect()` method still returns the index fingertip for compatibility.
- `PinchClickDetector` in `gestures.py`, a pure state machine with separate engage/release thresholds, stable-frame debounce, and one click intent per pinch cycle.
- Automated tests that do not require a webcam or Windows pointer.

The current default normalized thresholds are 0.35 to engage and 0.55 to release. Distance is divided by wrist-to-middle-MCP distance. The detector requires three consecutive engage frames and two consecutive release frames. These values are provisional and must be validated against real camera samples before they are treated as tuned defaults.

## Phase 4 click integration

- Pointer movement must be explicitly armed with P before click gestures can be enabled.
- Pinch clicks require a separate G activation and are off by default.
- The state machine is updated only while pointer movement and gesture input are armed.
- Tracking loss or disarm cancels the current gesture and requires a stable release before accepting another pinch.
- The open-palm emergency stop is independent of pointer/click activation and runs while the camera loop is processing frames. It requires five consecutive open-palm detections followed by a one-second hold. Tracking loss cancels the hold; after triggering, a stable closed-hand detection is required before another gesture can trigger. Space remains the keyboard fallback.
- The Windows adapter uses the Windows `SendInput` API for left-button down/up operations and checks that Windows accepted exactly one input event. The click controller attempts release in a finally path and retains pending-release state when release fails.
- Automated tests use a fake mouse backend; they do not prove physical click reliability.
- The application retries any pending release on tracking loss, Space, calibration restart, backend failure, and shutdown.
- Do not implement drag until pinch-to-click has passed hardware testing.
- Do not add dependencies for gesture math; the existing landmark data and Python standard library are sufficient.

## Phase 5 runtime diagnostics

The preview displays a rolling frame rate and mapped fingertip variation over the latest 30 frames. The fingertip variation is the RMS radial deviation in projection pixels around the sample centroid. To get a useful stationary measurement, keep the index fingertip still after calibration; deliberate hand movement will increase the displayed value. Tracking loss clears the variation samples. Metrics remain in memory only and are not logged or uploaded.

The displayed frame rate is a rolling processing-loop estimate, not end-to-end pointer latency. Latency still requires a separate physical measurement method. Do not interpret a single jitter reading as a calibrated accuracy result.

## Pointer stabilization

The pointer path uses a three-sample coordinate median to reject isolated landmark spikes, followed by the existing exponential smoothing and a 4-pixel default desktop dead zone. During pinch engagement and while a pinch is held, pointer updates are suspended so finger closure does not move the cursor. Filter history is retained and movement resumes after the gesture state clears.

These are conservative input filters, not a lighting correction system. The owner reported HW-55 to HW-59 passed on 2026-12-04, covering idle stability, isolated spikes, pinch cursor hold, recovery, and lighting stress. No numeric jitter or latency readings were supplied. If lighting changes cause landmark jitter, drift, or tracking loss, the upstream hand-tracking signal still needs attention. Keep the raw fingertip variation diagnostic when comparing room conditions. Do not increase smoothing indefinitely: excessive filtering makes the pointer lag behind the hand.

## Phase 5 calibration accuracy check

The V key starts a nine-point check after calibration and automatically arms pointer movement so the desktop cursor provides live feedback. Pinch clicks remain disabled throughout the check; G is intentionally blocked until the check is finished or cancelled. WallTouch overlays a yellow crosshair at the current reference point in the mirrored camera preview, using the inverse calibration transform to place the marker on the camera image. Place the index fingertip on the centre of that crosshair. The live sample count must reach 15 before Enter captures the point; the marker advances automatically after each capture. Ensure `--projection-width` and `--projection-height` match the projected desktop resolution. Before starting, use a ruler and removable tape to mark reference positions at 10%, 50%, and 90% of the projected surface width and height. Visit the targets left-to-right, top-to-bottom. Hold the index fingertip on each mark, wait until at least 15 recent mapped samples are available (the rolling buffer holds up to 30), then press Enter. Press Space to stop pointer movement, or Esc to cancel the check while leaving pointer movement armed.

WallTouch uses the coordinate-wise median of the recent raw mapped points, before pointer smoothing and the movement dead zone. It logs the expected and measured output coordinates, Euclidean error in projection pixels, and sample spread for each target. After all nine targets, it reports mean, RMS, and maximum error. These values include camera landmark noise and physical fingertip placement error as well as calibration mapping error. No results are saved to disk. No pass/fail threshold is defined until baseline measurements are collected.

## Automated checks

Run before pushing:

```powershell
python -m pytest
python -m ruff check .
```

GitHub Actions runs the same checks on Windows with Python 3.11 for pushes to main and pull requests targeting main. Tests must not require a physical webcam.

## Dependency decisions

- MediaPipe Tasks: maintained hand landmark API.
- OpenCV: desktop capture and preview; use the standard desktop wheel.
- NumPy: coordinate math and image processing.
- Pytest and Ruff: automated tests and linting.

Do not add dependencies without a concrete requirement and documented trade-off.

## Privacy review

MediaPipe's published privacy notice states that Tasks input data is processed on-device and is not sent to Google servers, but the SDK sends performance and API-utilization metrics to Google. The notice makes the application developer responsible for obtaining informed consent where required by applicable law.

WallTouch does not add its own analytics or telemetry. Do not describe the complete application as telemetry-free. No supported opt-out has been verified for the pinned Python package, and WallTouch currently has no setting that disables MediaPipe metrics.

See [MediaPipe Tasks privacy review](PRIVACY_REVIEW_2026-12-11.md) for findings, uncertainty, and release requirements. Treat a user-facing consent flow and a controlled network-behaviour check of the pinned Windows wheel as release blockers. Reassess after any MediaPipe version change.

## Code quality

- Keep modules small and responsibility-focused.
- Use type hints for public interfaces where useful.
- Handle exceptions at application boundaries and show actionable messages.
- Avoid broad exception swallowing.
- Add unit tests for coordinate math and state logic.
- Keep hardware-dependent checks separate from ordinary automated tests.

## Git workflow

- Use a short-lived feature branch for each coherent change.
- Make small commits with descriptive messages.
- Run tests and Ruff before opening a pull request.
- Review diffs for accidental files, local paths, credentials, and unrelated changes.
- Merge only after checks pass and hardware-dependent behavior has been tested where required.

## Hardware test reporting

Record the device, room conditions, test IDs, result, and observed limitations. Do not report a hardware test as passed unless it was actually performed. The owner-reported HW-55 to HW-59 pass is recorded in `docs/HARDWARE_TEST_PLAN.md`; numeric benchmark values were not provided.
