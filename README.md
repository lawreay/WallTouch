# WallTouch

**Turn any ordinary projector into an interactive touchscreen.**

WallTouch is an open-source computer-vision project exploring how a standard webcam can turn a projected computer display into an interactive surface. Users point at the projection; the software tracks a fingertip and, in later phases, maps deliberate gestures to desktop interaction.

The initial target is a Windows computer, webcam, projector, and flat projection surface.

## Project status

**Current milestone: Phase 1 - Webcam and hand tracking.**

The first implementation will open a webcam, detect a hand, track the index fingertip, and display tracking diagnostics. Projection calibration and desktop pointer control are intentionally deferred until tracking is reliable.

## Planned technology

- Python 3.11+
- OpenCV for camera capture and image processing
- MediaPipe for hand landmark detection (API and version compatibility to be verified during implementation)
- NumPy for coordinate calculations
- A lightweight preview interface; UI dependency to be selected during Phase 1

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
- Do not record or transmit camera footage.
- Keep pointer actions disabled until explicitly implemented and enabled.
- Build one testable phase at a time.
- Distinguish automated checks from physical hardware tests.

## Hardware

For the initial prototype:
- Windows 10/11 PC or laptop
- Built-in or USB webcam
- Projector (required for calibration and later interaction phases)
- Flat projection surface

## Development

See the [development guide](docs/DEVELOPMENT.md). Exact dependencies and setup commands will be added with the Phase 1 implementation after compatibility is verified.

## License

MIT License (planned; license file to be added before the first public release).
