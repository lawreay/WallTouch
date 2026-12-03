# Hardware Test Plan

Automated tests cannot prove camera visibility, projection geometry, or real-room tracking quality. These tests require the owner's physical equipment.

## Phase 1 equipment
- Windows 10/11 computer.
- Built-in or USB webcam.
- Adequate room lighting.
- Projector is not required for the first tracking tests.

## Before testing

1. Install the project dependencies using the [Development Guide](DEVELOPMENT.md).
2. Run `.\scripts\download_model.ps1` in PowerShell.
3. Start `python -m walltouch.main`.
4. Keep the camera connected and ensure other applications are not using it.

## Phase 1 test cases

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-01 | Camera opens | Start the app with the intended camera connected | Live preview appears |
| HW-02 | Missing camera | Start with an invalid camera index, e.g. `--camera-index 99` | Clear error; no crash loop |
| HW-03 | Hand detection | Place one hand in view | Index fingertip marker appears |
| HW-04 | Fingertip tracking | Move index finger slowly across the frame | Marker follows the index fingertip |
| HW-05 | Tracking loss | Move hand out of view and back | Status changes to no hand and recovers |
| HW-06 | Lighting variation | Repeat in brighter and dimmer room conditions | Limitations are visible and recorded |
| HW-07 | Shutdown | Press Q or Esc in the preview | Camera is released and process exits |

## Phase 2 and Phase 3
Once Phase 1 passes, test with the projector on:
- Camera sees all four projected corners.
- User's hand does not permanently obscure the target.
- Camera position remains fixed during calibration.
- Finger can reach all usable projection corners.
- Calibration remains accurate across the projected surface.
- Pointer movement remains disabled until P is pressed after calibration.
- Pressing P moves the pointer to the expected location on the primary display.
- Pressing Space stops movement immediately.
- Moving the hand out of view pauses pointer movement without disarming; movement resumes automatically when the fingertip is detected again.
- Restarting calibration and quitting both leave pointer movement disabled.
- Pointer movement is not mirrored or offset.
- Movement remains within the desktop bounds at all four projection corners.
- Repeat tests with the default smoothing and dead-zone settings, then record any jitter or noticeable lag.

## Test record template

- Date/time:
- Computer and operating system:
- Camera model / device index:
- Camera position:
- Projector model and resolution (if used):
- Room lighting:
- Test IDs:
- Result (pass / fail / blocked):
- Observed tracking loss or jitter:
- Notes / evidence:

Do not upload photos or video of people to the repository unless the people shown have explicitly agreed and the material is necessary.
