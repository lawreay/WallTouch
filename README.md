# WallTouch

**Turn any ordinary projector into an interactive touchscreen.**

WallTouch is an open-source computer-vision project that uses a standard webcam to track a hand, calibrate a projected surface, move the Windows desktop pointer, and provide deliberate touch-like gestures.

Initial target: Windows 10/11, Python 3.11, webcam, projector, and a flat projection surface.

## Project status

**Phase 4 pinch-to-click is implemented and owner-verified. Phase 5 reliability work is in progress; pointer stabilization has passed owner-reported hardware checks.**

The application opens a webcam, tracks the index fingertip, calibrates the projected surface, and moves the Windows desktop pointer after explicit activation. During temporary tracking loss, pointer movement pauses and resumes automatically when tracking returns. Space remains the emergency stop.

The owner has verified calibration, calibration restart, pointer activation, and automatic pointer recovery. On 2026-12-04, the owner reported that hardware checks HW-55 to HW-59 passed: idle stability, spike rejection, pinch cursor hold, post-pinch recovery, and lighting stress. These are qualitative checks; no numeric jitter or latency measurements were supplied. The pointer path cannot compensate for poor lighting that causes unstable or missing hand landmarks. The preview reports rolling FPS and mapped fingertip variation. The nine-point calibration accuracy check is implemented; its physical measurements and quantitative end-to-end latency remain outstanding.

The owner physically verified the emergency-stop controls on 2026-12-11, including the global keyboard stop, palm-brake toggle, Space stop, and pointer recovery. See [hardware verification record](docs/HARDWARE_VERIFICATION_2026-12-11.md).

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

- **I:** open About & Credits, Licence & Copyright, and Terms & Conditions. Use 1/2/3 to switch pages; I or Esc closes the panel. Opening the panel stops pointer and pinch input.
- **C:** begin calibration.
- **Four mouse clicks:** select top-left, top-right, bottom-right, bottom-left.
- **Enter:** complete calibration.
- **P:** arm pointer movement after calibration, with a visible fingertip.
- **G:** arm or disarm pinch-to-click after pointer movement is enabled.
- **H:** toggle the open-palm brake (enabled by default). Hold a stable open palm for about one second to disarm pointer movement and pinch clicks.
- **Space:** disarm pointer movement and pinch clicks immediately.
- **Ctrl + Shift + F12:** global Windows emergency stop, including when another application has focus.
- **R:** clear calibration and restart corner selection. If pointer movement or pinch clicks were armed before recalibration, they are restored after successful calibration when a fingertip is visible. Interaction remains stopped while corners are being selected; pinch clicks require a fresh stable finger release before another click.
- **V:** start a nine-point calibration accuracy check after calibration. Pointer movement activates immediately; pinch clicks remain disabled. Follow the yellow on-preview crosshair through nine targets at 10%, 50%, and 90% of the projected surface; hold the fingertip on each marker until 15 samples are ready, then press Enter. Press Space to stop pointer movement; Esc cancels the check.
- **Q / Esc:** quit (Esc also cancels an active calibration or accuracy check).

During temporary tracking loss, pointer movement pauses while the pointer remains armed. Movement resumes automatically when the fingertip is detected again. Pinch clicks are separately opt-in with G and require a stable finger release after activation or tracking loss before a new pinch can click.

## Privacy and safety

Camera frames are processed locally by WallTouch and are not recorded or uploaded by the application. **MediaPipe Tasks separately sends performance and API-usage metrics to Google.** Its published privacy notice says the input data itself is processed on-device and is not sent to Google servers. WallTouch does not add its own analytics or telemetry. Users should review the [MediaPipe Tasks privacy notice](https://developers.google.com/edge/mediapipe/solutions/privacy) before use.

Pointer movement and pinch clicks are opt-in through P and G. The V accuracy check arms pointer movement only. Space, H (when enabled), and Ctrl+Shift+F12 provide stop controls.

## Documentation

- [Project brief](docs/PROJECT_BRIEF.md)
- [Roadmap](docs/ROADMAP.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Development guide](docs/DEVELOPMENT.md)
- [Hardware test plan](docs/HARDWARE_TEST_PLAN.md)
- [Hardware verification record](docs/HARDWARE_VERIFICATION_2026-12-11.md)
- [Architecture decision records](docs/decisions/)
- [AI development instructions](AGENTS.md)

## About, credits, licence, and terms

Open the in-app information panel with **I**. It contains project details and third-party credits, a summary of the MIT licence and copyright, and the current Terms & Conditions. Use **1**, **2**, and **3** to switch sections; press **I** or **Esc** to close. Opening the panel disarms pointer movement and pinch clicks.

The WallTouch source code and project documentation are licensed under the [MIT License](LICENSE). This does not relicense third-party dependencies or the separately downloaded MediaPipe hand-landmarker model. Those components remain subject to their own licences and terms; review them before redistributing a packaged application. See [Terms & Conditions](docs/TERMS_AND_CONDITIONS.md) for the project-use notice.

## Roadmap

1. Webcam and hand tracking.
2. Four-corner projection calibration.
3. Safe pointer movement.
4. Pinch-to-click, then drag only after click reliability is proven.
5. Hardware reliability and Windows packaging.
