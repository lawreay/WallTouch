# Development Guide

## Supported development target
- Windows 10 or Windows 11, 64-bit.
- Python 3.11 or a later version supported by the selected computer-vision dependencies.
- A working webcam.
- Git.

Other operating systems may work later, but are not part of the initial support commitment.

## Initial setup
The application dependencies and exact install commands will be committed with the Phase 1 implementation. Until then, do not install packages globally or copy commands from outdated tutorials.

The intended workflow is:
1. Clone the repository.
2. Create a project-local virtual environment.
3. Install the pinned project dependencies.
4. Run automated checks.
5. Launch the webcam diagnostic application.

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
