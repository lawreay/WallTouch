# WallTouch Agent Instructions

## Project goal
Build WallTouch: software that lets a person interact with a projected computer display using a webcam and hand gestures.

## Source of truth
Before making changes, read:
- `README.md`
- `docs/PROJECT_BRIEF.md`
- `docs/ROADMAP.md`
- `docs/ARCHITECTURE.md`
- `docs/DEVELOPMENT.md`
- `docs/HARDWARE_TEST_PLAN.md`
- `docs/decisions/`

Keep these documents synchronized with meaningful architecture, scope, setup, or workflow changes.

## Working rules
1. Deliver the smallest testable increment. Do not implement future phases early.
2. Prefer readable, maintainable Python over clever abstractions.
3. Do not add dependencies without explaining why they are needed.
4. Keep camera processing local. Do not record, upload, or transmit camera frames unless the project owner explicitly approves a future feature.
5. Do not simulate successful hardware tests. Clearly distinguish automated tests from tests requiring the owner's webcam, projector, and physical environment.
6. Handle camera-open failures, missing devices, and lost tracking gracefully.
7. Keep configuration explicit and provide safe defaults.
8. Add or update tests and documentation with each meaningful implementation change.
9. Avoid unnecessary UI frameworks, plugins, cloud services, accounts, telemetry, and background services.
10. Keep all OS-level input behind the pointer backend and explicit user-controlled activation. Pointer movement uses P; pinch clicks require the separate G activation.
11. Use the maintained MediaPipe Tasks API. Do not copy examples based on the removed `mp.solutions` API.
12. Do not download model assets silently at runtime.
13. Gesture recognition must be a pure, testable state machine and must not call OS APIs directly.
14. Any mouse-button press must have guaranteed release paths for tracking loss, stop, calibration restart, errors, and shutdown.
15. Do not implement drag until pinch-to-click reliability is demonstrated on hardware.

## Current scope
The current milestone is Phase 5: reliability and release. Basic pinch-to-click and pointer stabilization (HW-55 to HW-59) have been owner-verified on the owner's Windows webcam/projector setup. The detailed HW-40 to HW-48 pinch regression checklist, quantitative calibration accuracy, end-to-end latency, sustained performance measurements, and release-readiness checks remain outstanding. Keep sensitivity adjustment, drag, right-click, double-click, multi-hand gestures, shortcuts, and gesture customization out of scope until core reliability evidence justifies expanding scope. Pointer movement uses P; pinch clicks require the separate G activation and must remain off by default. Keep drag, right-click, double-click, multi-hand gestures, shortcuts, and gesture customization out of scope until the reliability evidence justifies expanding scope.

## Quality expectations
- Python 3.11 for the initial Windows development target.
- Type hints for public functions where useful.
- Small modules with clear responsibilities.
- Useful error messages and structured logging where appropriate.
- Tests must not require a physical webcam unless explicitly marked as hardware tests.
- Keep secrets, local machine paths, and personal data out of the repository.
