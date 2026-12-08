# Hardware Test Plan

Automated tests cannot prove camera visibility, projection geometry, or real-room gesture reliability. These tests require the owner's physical equipment.

## Equipment and setup
- Windows 10/11 computer.
- Built-in or USB webcam.
- Projector and flat projection surface.
- Stable camera mount and normal classroom lighting.

## Phase 5 - Runtime performance diagnostics

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-50 | Rolling FPS | Run the application for at least two minutes after camera startup | FPS display settles and updates without freezing |
| HW-51 | Stationary fingertip variation | Calibrate, hold the index fingertip still near the center of the projection, and observe the variation value for 10 seconds | Value remains bounded and does not drift continuously |
| HW-52 | Tracking loss reset | Move the hand out of view, then return it | Variation returns to awaiting samples and repopulates after tracking resumes |
| HW-53 | Deliberate movement | Move the fingertip around the surface | Variation increases during movement; do not interpret it as stationary jitter |
| HW-54 | Lighting comparison | Repeat HW-50 and HW-51 in bright and dim room conditions | Record FPS and stationary variation for each condition |
| HW-55 | Pointer idle stability | Arm pointer with P, hold the index fingertip still for 10 seconds | **PASS (owner-reported, 2026-12-04):** cursor remained stable |
| HW-56 | Isolated tracking spike | Observe pointer while making slow, controlled movements | **PASS (owner-reported, 2026-12-04):** movement remained responsive and isolated jumps were acceptably reduced |
| HW-57 | Pinch cursor hold | Arm P and G, then slowly close thumb and index finger | **PASS (owner-reported, 2026-12-04):** cursor held during pinch and click interaction worked |
| HW-58 | Resume after pinch | Release fingers after HW-57 and move index fingertip slowly | **PASS (owner-reported, 2026-12-04):** pointer resumed smoothly |
| HW-59 | Lighting stress | Repeat HW-55 and HW-57 in bright, dim, and uneven lighting | **PASS (owner-reported, 2026-12-04):** user reported all stabilization checks good across tested lighting conditions |
| HW-60 | Nine-point calibration accuracy | Set `--projection-width` and `--projection-height` to the projected desktop resolution. Mark a 3×3 reference grid at 10%, 50%, and 90% of the projection width and height. Calibrate, press V, then hold the fingertip at each mark and press Enter after at least 15 samples are ready | Record per-point expected/measured coordinates and error, plus mean, RMS, and maximum error. Pointer movement and pinch clicks remain active from the moment V is pressed through all nine targets. Repeat the run to check consistency |

Pointer stabilization uses a three-sample median, exponential smoothing, and a 4-pixel default desktop dead zone. The pointer is held during pinch engagement/hold. The owner reported HW-55 to HW-59 passed on 2026-12-04. No numeric jitter, FPS, or latency readings were supplied, so this is qualitative hardware verification rather than a benchmark. The preview's FPS is a rolling processing-loop estimate, not end-to-end pointer latency. Fingertip variation is the RMS radial deviation of mapped points and should only be measured while holding the fingertip still. These diagnostics are in-memory only.

## Calibration interaction regression

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-61 | Restore pointer after recalibration | Arm pointer with P, move the cursor, press C, select four corners, and press Enter | Pointer remains stopped during calibration, then resumes automatically when a fingertip is visible |
| HW-62 | Restore pinch-click intent | With pointer active, arm clicks with G, then repeat HW-61 | Pointer resumes; clicks are re-armed but require a stable finger release before another click |
| HW-63 | Explicit stop overrides restoration | Start recalibration while pointer/clicks are armed, press Space during calibration, then finish calibration | Pointer and clicks remain disarmed |
| HW-64 | Cancel calibration | Start recalibration while interaction is armed, press Esc, then move the hand | No automatic pointer or click restoration |
| HW-65 | No accidental activation | Start calibration while pointer is disarmed, complete it, and show a hand | Pointer remains disarmed until P is pressed |

Calibration interaction is suspended while new corners are selected because the previous coordinate transform is no longer valid. After successful completion, WallTouch restores only the interaction state that was active before recalibration. If the fingertip is not visible at completion, restoration waits until tracking returns. Space, P, V, or cancelling calibration clears the pending restoration. Pinch-click restoration resets the gesture detector and requires a stable release before a new click.

## Accuracy-check activation regression

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-66 | Immediate activation with accuracy check | After calibration, press V and move the fingertip before capturing the first target | Pointer movement and pinch clicks are active immediately while the nine-point check remains active; no P or G press is required |
| HW-67 | Stop and cancel during accuracy check | Press V, then press Space; repeat and press Esc | Space immediately disarms pointer and clicks; Esc cancels the accuracy check while leaving pointer movement and pinch clicks armed |
| HW-68 | Global emergency stop without preview focus | Calibrate, arm pointer with P and clicks with G, then focus another ordinary application. Press Ctrl+Alt+Space while WallTouch remains running | Pointer movement and pinch clicks disarm even though the preview is not focused. Repeat while a pinch is held and confirm the mouse button is released. The chord triggers once per press and requires a fresh P/G or V action to re-arm |

The V key is an explicit user action that simultaneously starts the accuracy check and arms pointer movement and pinch clicks. Desktop control remains live during all nine measurements. Space immediately disarms both. Ctrl+Alt+Space also disarms both even when another ordinary application has focus, provided the WallTouch processing loop is running. The gesture detector resets on activation and requires a stable finger release before the first pinch can generate a click.

## Phase 5 - Calibration accuracy measurement

The V key starts a nine-point measurement after calibration. Use a ruler and removable tape to mark the projected rectangle at 10%, 50%, and 90% of its width and height. Capture targets in row-major order (top-left to bottom-right). Pressing V simultaneously arms desktop pointer movement and pinch clicks, so the cursor can move and pinch clicks can be generated throughout the measurement. At each mark, follow the yellow crosshair shown on the camera preview and hold the index fingertip on its centre until the preview shows at least 15 samples, then press Enter. The crosshair advances after each capture. Each capture uses the coordinate-wise median of up to 30 recent raw mapped points. The application logs expected and measured projection coordinates, Euclidean error in pixels, and sample spread. The completed run reports mean, RMS, and maximum error. Pointer movement and pinch clicks remain active during the check. A stable finger release is required before the first click. Press Space to stop desktop input; press Esc to cancel the accuracy check.

This measures raw calibration mapping before pointer smoothing/dead-zone filtering. It also includes hand-landmark noise and the user's physical placement error. It is a diagnostic, not a pass/fail test; do not invent an accuracy threshold before collecting baseline results. Results are printed to the application log and are not persisted.

## Phase 1 - Webcam and tracking

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-01 | Camera opens | Start the app with the intended camera | Live preview appears |
| HW-02 | Missing camera | Start with an invalid camera index | Clear error; no crash loop |
| HW-03 | Hand detection | Place one hand in view | Index fingertip marker appears |
| HW-04 | Fingertip tracking | Move index finger slowly | Marker follows the index fingertip |
| HW-05 | Tracking loss | Move hand out of view and back | No-hand status appears and tracking recovers |
| HW-06 | Lighting variation | Repeat in brighter and dimmer conditions | Limitations are visible and recorded |
| HW-07 | Shutdown | Press Q or Esc | Camera and detector are released |

## Phase 2 and Phase 3 - Calibration and pointer

The owner has reported successful testing of calibration, restart, pointer activation, and automatic pointer recovery. Use this checklist for repeat or regression testing:

- [x] Select all four projected corners and complete calibration.
- [x] Restart calibration and select all four corners again.
- [x] Enable pointer movement with P after calibration.
- [x] Stop pointer movement immediately with Space.
- [x] Move the hand out of view; pointer movement pauses without disarming.
- [x] Return the hand; pointer movement resumes without another P press.
- [ ] Record quantitative calibration accuracy across the projected surface.
- [ ] Measure end-to-end pointer latency and jitter.

The checked items reflect owner-reported hardware verification. Quantitative calibration accuracy, latency, and sustained performance measurements remain outstanding.

## Phase 4 - Pinch-to-click

The owner confirmed on 2026-12-03 that pinch-to-click worked on the Windows setup. The individual regression cases below have not yet been recorded, so keep them as the repeatable verification checklist. Run them on the owner's Windows computer with the projector and webcam. Arm pointer movement with P, then arm clicks separately with G. The preview must show the release/readiness state before testing pinch activation:

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-40 | Idle hand | Keep thumb and index apart while moving pointer | No click |
| HW-41 | Intentional pinch | After the preview is ready, bring thumb and index together and hold briefly | Exactly one left click |
| HW-42 | Held pinch | Keep fingers together for several seconds | No repeated clicks |
| HW-43 | Release and repeat | Separate fingers, then pinch again | Exactly one additional click |
| HW-44 | Tracking loss during pinch | Start a pinch, then move hand out of view | Any held mouse button is released; no stuck click |
| HW-45 | Emergency stop | Arm pointer with P, clicks with G, then press Space during/after pinch | Pointer and clicks are disarmed and mouse button is up |
| HW-46 | Calibration restart | Restart calibration during interaction | Pointer disarms and mouse button is up |
| HW-47 | Accidental movement | Move hand naturally without pinching | No unintended click |
| HW-48 | Lighting variation | Repeat pinch under different room lighting | Gesture remains stable or clearly reports tracking loss |

## Test record template

- Date/time:
- Computer and operating system:
- Camera model / device index:
- Camera position:
- Projector model and resolution:
- Room lighting:
- Test IDs:
- Result (pass / fail / blocked):
- Observed false detections, jitter, or latency:
- Notes / evidence:

Do not upload photos or video of people to the repository unless the people shown have explicitly agreed and the material is necessary.
