# Hardware Test Plan

This document records tests that require physical equipment. Automated tests cannot prove camera visibility, projection geometry, or real-room tracking quality.

## Phase 1 equipment
- Windows laptop or PC.
- Built-in or USB webcam.
- Adequate room lighting.
- Projector is optional for Phase 1; tracking is first validated in the webcam image.

## Phase 1 test cases

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-01 | Camera opens | Start the app with the intended camera connected | Live preview appears |
| HW-02 | Missing camera | Start with an invalid camera index | Clear error; no crash loop |
| HW-03 | Hand detection | Place one hand in view | Hand landmarks appear |
| HW-04 | Fingertip tracking | Move index finger slowly across the frame | Fingertip marker follows the index fingertip |
| HW-05 | Tracking loss | Move hand out of view and back | Tracking status changes and recovers |
| HW-06 | Lighting variation | Repeat in brighter and dimmer room conditions | Limitations are visible and recorded |
| HW-07 | Shutdown | Close the application normally | Camera is released and process exits |

## Phase 2 and later
Once Phase 1 passes, test with the projector on:
- Camera sees all four projected corners.
- User's hand does not permanently obscure the target.
- Camera position remains fixed during calibration.
- Finger can reach all usable projection corners.
- Calibration remains accurate across the projected surface.
- Pointer movement is not mirrored or offset.
- Tracking loss does not trigger clicks or leave a drag active.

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
