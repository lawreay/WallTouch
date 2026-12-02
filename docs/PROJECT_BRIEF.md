# WallTouch Project Brief

## 1. Summary
WallTouch aims to make an ordinary projected computer display interactive using a standard webcam and computer vision. The user points at the projected image with a finger; software tracks the finger and, in later phases, maps it to desktop pointer actions.

The intended initial environment is a Windows laptop or PC, a projector, a webcam, and a reasonably flat projection surface.

## 2. Problem
Interactive whiteboards and touch-enabled projectors can be expensive or unavailable. Many classrooms already have a computer, projector, and webcam. WallTouch investigates whether those existing devices can provide useful, low-cost interaction.

## 3. Product goal
Deliver a responsive and understandable system that can:
- Detect a hand through a webcam.
- Track the index fingertip.
- Calibrate the projected quadrilateral.
- Map fingertip movement to the projected display.
- Provide deliberate click and drag gestures.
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

## 5. Primary user and environment
The first target user is a presenter or teacher using a Windows computer and projector in a classroom. The first tests will use the available webcam and projector rather than requiring custom hardware.

## 6. Product principles
1. Local-first: camera frames are processed on the user's computer.
2. User-controlled: no pointer actions until the user enables interaction.
3. Observable: show tracking status and calibration feedback.
4. Robust: handle poor lighting, occlusion, camera failure, and tracking loss.
5. Incremental: each phase must produce a testable result before the next begins.
6. Affordable: prefer equipment people already own.
7. Transparent: document any network or metrics behavior introduced by third-party SDKs.

## 7. Success criteria
The project is not successful merely because a hand landmark appears on screen. It must eventually demonstrate:
- Stable fingertip tracking across the usable projected area.
- Repeatable calibration.
- Acceptable pointer latency and jitter.
- Deliberate clicks with a low accidental-activation rate.
- Recovery after the hand leaves and re-enters the camera view.
- Usability in a real room with normal classroom lighting.

Numeric performance targets will be set after baseline hardware measurements, not invented in advance.

## 8. Current milestone
**Phase 3: Safe pointer movement.**

Use the completed four-corner calibration to map the tracked fingertip to the Windows primary desktop. Pointer movement must remain disabled until explicitly enabled, use smoothing and a dead zone, and disarm immediately on tracking loss or a stop command. Clicking and dragging remain out of scope.
