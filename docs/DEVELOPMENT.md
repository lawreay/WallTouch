# Development Guide

## Supported development target
- Windows 10 or Windows 11, 64-bit.
- Python 3.11.
- A working webcam for Phase 1 hardware tests.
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
- `--width 640 --height 480`: request a different capture resolution.
- `--model path\to\hand_landmarker.task`: use a model file at another path.

Press Q or Esc in the preview window to exit.

## Automated checks

Run before pushing:

```powershell
python -m pytest
python -m ruff check .
```

GitHub Actions runs the same checks on Windows with Python 3.11 for pull requests targeting main. Tests do not open a physical webcam and do not prove tracking quality in a real room.

## Dependency decisions

- **MediaPipe 1.2.3:** use the maintained MediaPipe Tasks API, not the removed legacy `mp.solutions` API.
- **OpenCV 4.13.0.92:** use the standard desktop wheel because Phase 1 needs `cv2.imshow()`. Do not install an additional OpenCV variant in the same environment.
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

Suggested branch format: `feature/phase-1-webcam-hand-tracking`.

## Hardware test reporting
When a test requires a physical webcam or projector, mark it as a hardware test. Record the device, room conditions, result, and observed limitations. Do not report a hardware test as passed unless it was actually performed.
