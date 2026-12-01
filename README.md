# WallTouch

**Turn any ordinary projector into an interactive touchscreen.**

WallTouch is an open-source computer-vision project exploring how a standard webcam can turn a projected computer display into an interactive surface. The first prototype tracks an index fingertip in a webcam preview. Projection calibration and desktop pointer interaction come later.

Initial target: Windows 10/11, Python 3.11, webcam, projector, and a flat projection surface.

## Project status

**Phase 1 implementation: ready for owner hardware testing.**

The application opens a webcam, detects one hand, highlights the index fingertip, and displays normalized coordinates and FPS. The application does not move the mouse, click, drag, or calibrate a projector.

Automated checks cover core logic and error handling. Actual camera tracking quality still requires testing on the target computer.

## Technology

- Python 3.11
- OpenCV 4.13 for camera capture and preview
- MediaPipe 1.2 Tasks API for hand landmark detection
- NumPy 2.2
- Pytest and Ruff

Runtime dependencies are pinned in `pyproject.toml`. Development tools are pinned in `requirements-dev.txt`.

## Quick start

Install 64-bit Python 3.11 and Git. Then run these commands in PowerShell:

```powershell
git clone https://github.com/lawreay/WallTouch.git
cd WallTouch
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

Download and verify the official MediaPipe hand model. This is an explicit one-time step; the application never downloads model files at startup.

```powershell
.\scripts\download_model.ps1
```

Run automated checks:

```powershell
python -m pytest
python -m ruff check .
```

Start the webcam tracker:

```powershell
python -m walltouch.main
```

Press **Q** or **Esc** to quit.

### Camera selection

If the default camera is unavailable, try another device index:

```powershell
python -m walltouch.main --camera-index 1
```

You can also request a different capture size:

```powershell
python -m walltouch.main --width 640 --height 480
```

## What to expect

- A mirrored live webcam preview.
- A fingertip marker when a hand is detected.
- Normalized X/Y fingertip coordinates.
- Current preview FPS.
- A clear no-hand status when tracking is lost.

The first hand detected is tracked. The preview is mirrored for natural interaction, and the same mirrored frame is used for detection.

## Privacy and safety

Camera frames are processed locally by WallTouch and are not recorded or uploaded by the application. MediaPipe SDK metrics are a separate third-party consideration documented in [Development](docs/DEVELOPMENT.md). No desktop input actions are implemented in this phase.

## Documentation

- [Project brief](docs/PROJECT_BRIEF.md)
- [Roadmap](docs/ROADMAP.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Development guide](docs/DEVELOPMENT.md)
- [Hardware test plan](docs/HARDWARE_TEST_PLAN.md)
- [Architecture decision records](docs/decisions/)
- [AI development instructions](AGENTS.md)

## Roadmap

1. Webcam and hand tracking.
2. Four-corner projection calibration.
3. Safe pointer movement.
4. Pinch-to-click and drag.
5. Hardware reliability and Windows packaging.

## License

MIT License (planned; license file to be added before the first public release).
