# Development Guide

## Supported development target
- Windows 10 or Windows 11, 64-bit.
- Python 3.11.
- A working webcam for tracking and a projector for physical calibration tests.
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

The project metadata and pinned runtime dependencies live in `pyproject.toml`. The editable local package is installed by `requirements.txt`; development tools are pinned in `requirements-dev.txt`. Use the project-local virtual environment.

## Model asset

MediaPipe Tasks requires a separate Hand Landmarker `.task` model. Download it explicitly:

```powershell
.\scripts\download_model.ps1
```

The script downloads Google's version-pinned float16 model into `models/hand_landmarker.task` and verifies its SHA-256 checksum before installing it. The model is excluded from Git. WallTouch does not download model files silently at application startup.

Official model URL:
`https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task`

## Run the application

```powershell
python -m walltouch.main
```

Optional arguments:

- `--camera-index 1`: select another webcam device.
- `--width 640 --height 480`: request a different camera resolution.
- `--projection-width 1920 --projection-height 1080`: set the virtual projection coordinate dimensions.
- `--pointer-smoothing 0.35`: smoothing factor from just above 0 (slower) to 1 (no smoothing).
- `--pointer-dead-zone 1.5`: minimum desktop movement in pixels before a pointer update is sent.
- `--model path\to\hand_landmarker.task`: use a model file at another path.

## Interactive calibration

The current calibration workflow selects the four projected surface corners directly in the mirrored camera preview. The projected surface must be visible in the webcam image.

1. Press `C` to begin calibration.
2. Click the visible top-left, top-right, bottom-right, and bottom-left corners of the projected surface in that order.
3. Check the numbered markers and quadrilateral overlay.
4. Press `Enter` to calculate and activate the transform for this application session.
5. Move your index finger and inspect the mapped coordinate and position inset.
6. Press `R` to restart calibration, or `C` to begin a new calibration.
7. Press `Esc` to cancel an in-progress calibration, or `Q` to quit.
8. Click the preview window to give it keyboard focus. Make sure the index fingertip is visible, then press `P` to enable pointer movement.
9. Press `Space` to disarm pointer movement immediately. If fingertip tracking is temporarily lost, movement pauses while the pointer remains armed. Movement resumes automatically when the fingertip is detected again; pressing `P` again is not required.
10. To recalibrate, press `R` (or `C`), select all four corners again, press `Enter`, and then press `P` if pointer movement is needed. Restart clears the old corner selections and transform; it does not restore the previous points automatically.

The preview's status header is outside the camera image. Calibration is not saved between application runs. The virtual output defaults to 1280 x 720; use the projection arguments to match the projector's configured resolution. Pointer movement maps to the Windows primary display, so the projector should be mirrored or configured as the primary display for this initial implementation.

Pointer movement is disabled by default. This phase does not generate clicks or keystrokes. Use the Space stop control before repositioning equipment or changing the display setup.

## Automated checks

Run before pushing:

```powershell
python -m pytest
python -m ruff check .
```

GitHub Actions runs the same checks on Windows with Python 3.11 for pull requests targeting main. Tests do not open a physical webcam or prove calibration quality in a real room.

## Dependency decisions

- **MediaPipe 1.2.3:** use the maintained MediaPipe Tasks API, not the removed legacy `mp.solutions` API.
- **OpenCV 4.13.0.92:** use the standard desktop wheel because the app needs `cv2.imshow()` and mouse callbacks. Do not install an additional OpenCV variant in the same environment.
- **NumPy 2.2.6:** pinned for the Python 3.11 baseline.
- **Pytest and Ruff:** pinned in the development requirements for repeatable tests and linting.

## Privacy review

MediaPipe's published privacy notice says Tasks API inputs are processed on-device and are not sent to Google servers, but the SDK sends performance and usage metrics. This is not the same as sending camera frames. WallTouch itself will not add analytics or telemetry. Before release, review whether the SDK metrics can be disabled and document the outcome; do not claim that the application makes no network requests until verified.

## Configuration principles
- Make the camera device index configurable.
- Use conservative defaults.
- Report camera initialization failures clearly.
- Avoid hard-coded machine-specific paths.
- Do not commit local environment files or captured camera footage.

## Code quality
- Keep modules small and responsibility-focused.
- Use type hints for public interfaces where they improve clarity.
- Handle exceptions at application boundaries and show actionable messages.
- Avoid broad exception swallowing.
- Add unit tests for coordinate math and state logic.
- Keep hardware-dependent checks separate from ordinary automated tests.

## Git workflow
- Use a short-lived feature branch for each coherent change.
- Make small commits with descriptive messages.
- Run relevant tests before opening a pull request.
- Review the diff for accidental files, local paths, credentials, and unrelated changes.
- Merge only after the change is reviewed and checks pass.

Suggested branch format: `feature/phase-3-safe-pointer-movement`.

## Hardware test reporting
When a test requires a physical webcam or projector, mark it as a hardware test. Record the device, room conditions, result, and observed limitations. Do not report a hardware test as passed unless it was actually performed.
