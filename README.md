# WallTouch

**Turn any ordinary projector into an interactive touchscreen.**

WallTouch is an open-source computer-vision project that uses a standard webcam to track a hand, calibrate a projected surface, move the Windows desktop pointer, and provide deliberate touch-like gestures.

Initial target: Windows 10/11, Python 3.11, webcam, projector, and a flat projection surface.

## Project status

**Phase 4 pinch-to-click is implemented and owner-verified. Phase 5 reliability work is in progress; pointer stabilization has passed owner-reported hardware checks.**

The application opens a webcam, tracks the index fingertip, calibrates the projected surface, and moves the Windows desktop pointer after explicit activation. During temporary tracking loss, pointer movement pauses and resumes automatically when tracking returns. Space remains the emergency stop.

The owner has verified calibration, calibration restart, pointer activation, and automatic pointer recovery. On 2026-12-04, the owner reported that hardware checks HW-55 to HW-59 passed: idle stability, spike rejection, pinch cursor hold, post-pinch recovery, and lighting stress. These are qualitative checks; no numeric jitter or latency measurements were supplied. The pointer path cannot compensate for poor lighting that causes unstable or missing hand landmarks. The preview reports rolling FPS and mapped fingertip variation. The nine-point calibration accuracy check is implemented; its physical measurements and quantitative end-to-end latency remain outstanding.

Phase 4 now includes a unit-tested pinch state machine and live left-click integration. Pointer movement is armed with P; pinch clicks require the separate G activation. Each stable pinch generates one left click, with a guaranteed release attempt. The owner confirmed that basic pinch-to-click works on the Windows setup. The full HW-40 to HW-48 regression checklist and threshold characterization remain outstanding. Drag is deferred until the complete reliability checks pass.

## Technology

- Python 3.11
- OpenCV for camera capture and preview
- MediaPipe Tasks API for hand landmark detection
- NumPy for coordinate and image processing
- Pytest and Ruff for automated quality checks

Runtime dependencies are pinned in `pyproject.toml`; development tools are pinned in `requirements-dev.txt`.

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

Start WallTouch:

```powershell
python -m walltouch.main
```

## Current controls

- **C:** begin calibration.
- **Four mouse clicks:** select top-left, top-right, bottom-right, bottom-left.
- **Enter:** complete calibration.
- **P:** arm pointer movement after calibration, with a visible fingertip.
- **G:** arm or disarm pinch-to-click after pointer movement is enabled.
- **Space:** disarm pointer movement and pinch clicks immediately.
- **R:** clear calibration and restart corner selection. If pointer movement or pinch clicks were armed before recalibration, they are restored after successful calibration when a fingertip is visible. Interaction remains stopped while corners are being selected; pinch clicks require a fresh stable finger release before another click.
- **V:** start a nine-point calibration accuracy check after calibration. Pointer movement and pinch clicks activate immediately at the same time. Follow the yellow on-preview crosshair through nine targets at 10%, 50%, and 90% of the projected surface; hold the fingertip on each marker until 15 samples are ready, then press Enter. Press Space to stop pointer and clicks; Esc cancels the check.
- **Q / Esc:** quit (Esc also cancels an active calibration or accuracy check).

During temporary tracking loss, pointer movement pauses while the pointer remains armed. Movement resumes automatically when the fingertip is detected again. Pinch clicks are separately opt-in with G and require a stable finger release after activation or tracking loss before a new pinch can click.

## Privacy and safety

Camera frames are processed locally by WallTouch and are not recorded or uploaded by the application. MediaPipe SDK metrics are a separate third-party consideration documented in [Development](docs/DEVELOPMENT.md). Pointer movement and pinch clicks are opt-in through P and G, or are both armed immediately when the user presses V to start the nine-point accuracy check. This is an explicit opt-in to live desktop control during measurement. Space always disarms both.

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
4. Pinch-to-click, then drag only after click reliability is proven.
5. Hardware reliability and Windows packaging.
