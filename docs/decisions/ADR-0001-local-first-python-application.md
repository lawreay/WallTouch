# ADR-0001: Local-first Python application

- **Status:** Accepted for the initial prototype
- **Date:** 2026-12-01

## Context
WallTouch needs real-time webcam capture and hand landmark detection, followed by geometric mapping and optional desktop pointer control. The first target is a Windows computer with a webcam and projector. The project has limited time and should validate the core interaction before adding packaging or broader platform support.

## Decision
Build the initial prototype as a local Python application. Use OpenCV for camera capture and preview, and evaluate MediaPipe for hand landmark detection. Use NumPy for numerical coordinate transformations when calibration is introduced.

Keep desktop pointer control behind a separate adapter and defer it until after tracking and calibration are validated.

Do not require a cloud service, account, database, telemetry, or network connection for normal operation.

## Consequences
### Positive
- Direct access to mature computer-vision libraries.
- Fast iteration on webcam and tracking behavior.
- No backend hosting or recurring cloud cost.
- Camera frames remain on the local computer by default.

### Trade-offs
- Python dependency and packaging compatibility must be managed.
- Real-time performance depends on the target computer and camera.
- OS pointer integration will need platform-specific testing.

## Revisit when
Revisit this decision if measured performance is inadequate, dependency compatibility blocks supported hardware, or there is a concrete requirement for another operating system.
