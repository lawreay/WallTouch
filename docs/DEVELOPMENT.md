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

The runtime dependencies are pinned in `requirements.txt`. Development tools are pinned in `requirements-dev.txt`, which includes the runtime file. Use the project-local virtual environment; do not install project packages globally.

If script execution policy prevents activation, invoke the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
```

## Automated checks

Run before pushing:

```powershell
python -m pytest
python -m ruff check .
```

GitHub Actions runs the same checks on Windows with Python 3.11 for pushes to the main and feature/fix branches, and for pull requests targeting main.

The current tests are dependency smoke tests. They do not open a webcam and do not prove that hand tracking works in a real room.

## Dependency decisions

- **MediaPipe 1.2.3:** use the maintained MediaPipe Tasks API. The legacy `mp.solutions` API has been removed from current releases.
- **OpenCV 4.13.0.92:** use the standard desktop wheel because Phase 1 needs `cv2.imshow()`. Do not install an additional OpenCV variant in the same environment.
- **NumPy 2.2.6:** pinned for the Python 3.11 baseline.
- **Pytest and Ruff:** pinned in the development requirements for repeatable tests and linting.

The Hand Landmarker model asset will be added as a documented, versioned download step when Phase 1 is implemented. Large model binaries should not be committed to Git.

## Privacy review

MediaPipe's published privacy notice says Tasks API inputs are processed on-device and are not sent to Google servers, but that the SDK sends performance and usage metrics. This is not the same as sending camera frames. WallTouch itself will not add analytics or telemetry. Before release, review whether the SDK metrics can be disabled and document the outcome; do not claim that the application makes no network requests until verified.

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

Suggested branch format: `feature/phase-1-camera-preview`.

## Hardware test reporting
When a test requires a physical webcam or projector, mark it as a hardware test. Record the device, room conditions, result, and observed limitations. Do not report a hardware test as passed unless it was actually performed.
