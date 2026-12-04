# WallTouch Project Brief

## 1. Summary
WallTouch makes an ordinary projected computer display interactive using a standard webcam and computer vision. It tracks a presenter's index fingertip, calibrates the projected surface, moves the Windows desktop pointer, and adds deliberate touch-like gestures.

The initial environment is a Windows 10/11 computer, projector, webcam, and reasonably flat projection surface.

## 2. Problem
Interactive whiteboards and touch-enabled projectors can be expensive or unavailable. Many classrooms already have a computer, projector, and webcam. WallTouch investigates whether those existing devices can provide useful, low-cost interaction.

## 3. Product goal
Deliver a responsive and understandable system that can:
- Detect a hand through a webcam.
- Track the index fingertip and the landmarks needed for gestures.
- Calibrate the projected quadrilateral.
- Map fingertip movement to the projected display.
- Provide deliberate, reliable clicks and eventually dragging.
- Control the computer pointer safely and predictably.

## 4. Non-goals for the first release
- Multi-user tracking.
- Voice commands.
- Mobile applications.
- Cloud processing, accounts, or WallTouch-managed telemetry.
- Recording or storing camera footage.
- Gesture-driven system shortcuts.
- Support for every operating system or camera configuration.
- Replacing a physical touchscreen in safety-critical or precision-critical use.
- A configurable gesture/key-mapping interface before the core interactions are reliable.

## 5. Primary user and environment
The first target user is a presenter or teacher using a Windows computer and projector in a classroom. Initial tests use available webcam and projector equipment rather than requiring custom hardware.

## 6. Product principles
1. Local-first: camera frames are processed on the user's computer.
2. User-controlled: pointer movement and clicks require explicit activation.
3. Observable: show tracking, calibration, and gesture feedback.
4. Robust: handle poor lighting, occlusion, camera failure, and tracking loss.
5. Safe: never leave a mouse button held after tracking loss, stop, or shutdown.
6. Incremental: each phase must produce a testable result before the next begins.
7. Affordable: prefer equipment people already own.
8. Transparent: document third-party SDK network or metrics behavior.

## 7. Success criteria
The project is not successful merely because a hand landmark appears on screen. It must demonstrate:
- Stable fingertip tracking across the usable projected area.
- Repeatable calibration.
- Acceptable pointer latency and jitter.
- Deliberate clicks with a low accidental-activation rate.
- No stuck mouse button during tracking loss or application shutdown.
- Recovery after the hand leaves and re-enters the camera view.
- Usability in a real room with normal classroom lighting.

Numeric performance targets will be set after baseline hardware measurements, not invented in advance.

## 8. Current milestone
**Phase 5: Reliability and release.**

Phases 0-3 are implemented. The owner has verified calibration, calibration restart, pointer activation, emergency stop, and automatic pointer recovery on the test setup. Pointer stabilization now includes a short median filter and cursor hold during pinch engagement/hold. The owner reported that hardware checks HW-55 to HW-59 passed on 2026-12-04. This is qualitative verification. A nine-point calibration accuracy measurement workflow is implemented; physical measurements, quantitative latency, jitter, and sustained performance results remain outstanding and are tracked under Phase 5.

Phase 4 now integrates the pure pinch detector with live hand tracking and Windows left-click input. Pointer movement is armed with P; pinch clicks are separately armed with G and remain off by default. Each stable pinch generates one left click, and the click controller attempts release even when the press path fails. The owner confirmed that basic pinch-to-click works on the Windows setup. The detailed HW-40 to HW-48 regression checklist and threshold characterization remain outstanding. Drag remains gated.
