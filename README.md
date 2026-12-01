# WallTouch

**Turn any ordinary projector into an interactive touchscreen.**

WallTouch is an open-source computer-vision project exploring how a standard webcam can turn a projected computer display into an interactive surface. Users point at the projection; the software tracks a fingertip and, in later phases, maps deliberate gestures to desktop interaction.

The initial target is a Windows computer, webcam, projector, and flat projection surface.

## Project status

**Current milestone: Phase 1 - Webcam and hand tracking.**

The project foundation is in place. The first application milestone will open a webcam, detect a hand, track the index fingertip, and display tracking diagnostics. Projection calibration and desktop pointer control are intentionally deferred until tracking is reliable.

## Technology

- Python 3.11
- OpenCV 4.13 for camera capture and preview
- MediaPipe 1.2 Tasks API for hand landmark detection
- NumPy 2.2 for numerical operations
- Pytest and Ruff for automated checks

Runtime versions are pinned in `requirements.txt`; development tools are pinned in `requirements-dev.txt`. The initial target uses the maintained MediaPipe Tasks API, not the removed legacy `mp.solutions` interface.

## Privacy note

Camera frames are processed on-device and WallTouch will not record or upload camera footage by default. However, Google's MediaPipe privacy notice states that MediaPipe Tasks APIs send performance and usage metrics. Those metrics are separate from camera frames, but this means we must not promise zero network traffic. We will review available controls and document the behavior before release.

## Roadmap

1. **Webcam and hand tracking:** camera preview, hand detection, fingertip tracking, diagnostics.
2. **Projection calibration:** four-corner calibration and camera-to-projection mapping.
3. **Pointer movement:** stable cursor mapping, smoothing, and an explicit safety gate.
4. **Touch interaction:** deliberate click and drag gestures.
5. **Reliability and release:** lighting, latency, hardware compatibility, and Windows packaging.

## Documentation

- [Project brief](docs/PROJECT_BRIEF.md)
- [Roadmap](docs/ROADMAP.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Development guide](docs/DEVELOPMENT.md)
- [Hardware test plan](docs/HARDWARE_TEST_PLAN.md)
- [Architecture decision records](docs/decisions/)
- [AI development instructions](AGENTS.md)

## Core principles

- Process camera frames locally by default.
- Do not record or upload camera footage.
- Keep pointer actions disabled until explicitly implemented and enabled.
- Build one testable phase at a time.
- Distinguish automated checks from physical hardware tests.

## Hardware

For the initial prototype:
- Windows 10/11 PC or laptop, 64-bit
- Built-in or USB webcam
- Projector (required for calibration and later interaction phases)
- Flat projection surface

## Quick start

Install 64-bit Python 3.11 and Git, then clone the repository:

```powershell
git clone https://github.com/lawreay/WallTouch.git
cd WallTouch
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m pytest
python -m ruff check .
```

If PowerShell blocks virtual-environment activation, use the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
```

The webcam application and its model asset are introduced in the Phase 1 implementation. Do not install packages globally.

## Development

See the [development guide](docs/DEVELOPMENT.md) for setup, checks, and contribution workflow.

## License

MIT License (planned; license file to be added before the first public release).
