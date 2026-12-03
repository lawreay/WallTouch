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
5. Do not simulate successful hardware tests. Clearly distinguish automated tests from tests that require the owner's webcam, projector, and physical environment.
6. Handle camera-open failures, missing devices, and lost tracking gracefully.
7. Keep configuration explicit and provide safe defaults.
8. Add or update tests and documentation with each meaningful implementation change.
9. Avoid unnecessary UI frameworks, plugins, cloud services, accounts, telemetry, and background services.
10. Do not make OS-level mouse clicks or keystrokes until the interaction feature is explicitly implemented and user-controlled.
11. Use the maintained MediaPipe Tasks API. Do not copy examples based on the removed `mp.solutions` API.
12. Do not download model assets silently at runtime. Document the model source and provide a clear missing-asset error.

## Current scope
The current milestone is Phase 3: safe desktop pointer movement. Implement calibrated coordinate mapping to the Windows primary display, smoothing, a dead zone, explicit activation and emergency stop, and temporary tracking-loss pause without disarming the pointer.

Do not implement clicking, dragging, gesture commands, or calibration persistence in Phase 3.

## Quality expectations
- Python 3.11 for the initial Windows development target.
- Type hints for public functions where useful.
- Small modules with clear responsibilities.
- Useful error messages and structured logging where appropriate.
- Tests must not require a physical webcam unless explicitly marked as hardware tests.
- Keep secrets, local machine paths, and personal data out of the repository.
