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
| HW-60 | Nine-point calibration accuracy | Set `--projection-width` and `--projection-height` to the projected desktop resolution. Mark a 3×3 reference grid at 10%, 50%, and 90% of the projection width and height. Calibrate, press V, then hold the fingertip at each mark and press Enter after at least 15 samples are ready | Record per-point expected/measured coordinates and error, plus mean, RMS, and maximum error. Pointer movement activates immediately and remains active through all nine targets. Pinch clicks remain disabled. Repeat the run to check consistency |

Pointer stabilization uses a three-sample median, exponential smoothing, and a 4-pixel default desktop dead zone. The pointer is held during pinch engagement/hold. The owner reported HW-55 to HW-59 passed on 2026-12-04. No numeric jitter, FPS, or latency readings were supplied, so this is qualitative hardware verification rather than a benchmark. The preview's FPS is a rolling processing-loop estimate, not end-to-end pointer latency. Fingertip variation is the RMS radial deviation of mapped points and should only be measured while holding the fingertip still. These diagnostics are in-memory only.

## Gesture emergency stop

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-69 | Open-palm emergency stop | Calibrate, arm pointer with P and clicks with G, then hold an open five-finger palm steadily in camera view for about one second | Pointer and clicks disarm; any held mouse button is released; accuracy check is cancelled if active |
| HW-70 | Gesture stop is one-shot | Keep the open palm visible after HW-69 | No repeated stop events occur |
| HW-71 | Gesture stop re-arm | After HW-69, close the hand and hold it closed for several frames, then show an open palm again | A new one-second open-palm hold triggers the stop again |
| HW-72 | Tracking loss during gesture | Begin holding an open palm, then move the hand out of view before one second | No emergency stop is triggered; pointer state is unchanged |

The open-palm stop is processed by the camera loop, so it cannot operate if the camera/tracker fails or the application loop is blocked. Space and the global keyboard stop remain independent fallback controls. Validate false positives and missed detections under the room's actual lighting and camera placement before relying on the gesture.

## Global keyboard emergency stop

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-73 | Stop without preview focus | Calibrate, arm pointer with P and clicks with G, focus another ordinary application, then press Ctrl+Shift+F12 | Pointer movement and pinch clicks disarm while WallTouch remains running in the background |
| HW-74 | Release held mouse button | Arm pointer and clicks, hold a pinch so the mouse button may be down, then press Ctrl+Shift+F12 from another application | WallTouch attempts immediate mouse-button release and remains disarmed |
| HW-75 | One trigger per key press | Press and hold Ctrl+Shift+F12, then release all keys and press the chord again | One stop event per press; a fresh P/G or V action is required to re-arm |

The global chord is polled by the WallTouch processing loop. It does not require preview focus, but cannot respond while the loop is blocked, the process is suspended, or Windows is showing a secure desktop. Space remains the focused-preview fallback.

## Palm-brake toggle

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-76 | Disable palm brake | Start WallTouch, confirm the preview reports PALM BRAKE: ON, press H, then hold an open palm for more than one second | Preview reports OFF; open-palm detection does not stop pointer or clicks |
| HW-77 | Re-enable palm brake | Press H to turn the brake ON, then close the hand and show a fresh open palm for one second | Preview reports ON; the fresh open-palm hold disarms pointer and clicks |
| HW-78 | Re-enable while palm is held | Turn the brake OFF, hold an open palm, then press H without closing the hand | Brake reports ON but does not trigger; close the hand until release is accepted, then show a fresh open palm for one second to trigger |

The H toggle affects only the open-palm gesture. Space and Ctrl+Shift+F12 remain available regardless of the palm-brake setting. The default state is ON.

## Projection boundary safety

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-79 | Pointer at calibrated boundary | Calibrate, arm pointer, and slowly move the fingertip along each projected edge and corner | Pointer remains responsive up to the inclusive calibrated boundary |
| HW-80 | Pointer outside calibrated surface | Move the fingertip just beyond each edge while pointer movement is armed | Pointer movement pauses at its last valid position; it does not slide along or clamp to the desktop edge |
| HW-81 | Pinch outside and re-entry | Arm clicks, move the hand outside the calibrated surface, pinch and hold, then return inside without releasing | No click occurs outside or immediately on re-entry. A stable finger release inside the surface is required before a fresh pinch can click |

**Owner-reported hardware result (2026-12-13): HW-79, HW-80, and HW-81 PASS.** The owner tested pointer response at the calibrated boundary, pointer pause outside the surface, and pinch rejection/re-arm after leaving and re-entering the surface. See [hardware verification record](HARDWARE_VERIFICATION_2026-12-13.md).

Out-of-bounds mapped coordinates are treated as unavailable input before both pointer and gesture processing. These tests require physical confirmation because camera perspective and the actual projection boundary affect how easily a user can cross the edge.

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
| HW-66 | Pointer remains active during accuracy check | After calibration, press V and move the fingertip before capturing the first target. Continue moving between all nine targets | Pointer movement activates immediately and follows the fingertip throughout the check. No additional P press is required. Pinch clicks remain disabled |
| HW-67 | Space stops pointer during accuracy check | Press V, then press Space and move the fingertip | Pointer movement stops immediately; the accuracy check remains active until cancelled or completed |
| HW-68 | Esc cancels accuracy check without disabling pointer | Press V, move the pointer, then press Esc and continue moving | Accuracy check is cancelled; pointer movement remains active. Pinch clicks remain disabled |

The V key starts the accuracy check and arms pointer movement only. Pinch clicks remain disabled because they are unnecessary for measuring calibration and could interfere with target placement. The pointer must remain responsive throughout all nine measurements. Space disarms pointer movement; Esc cancels only the accuracy check and leaves pointer movement armed.

## Phase 5 - Calibration accuracy measurement

The V key starts a nine-point measurement after calibration. Use a ruler and removable tape to mark the projected rectangle at 10%, 50%, and 90% of its width and height. Capture targets in row-major order (top-left to bottom-right). Pressing V arms desktop pointer movement only, so the cursor can show the mapped fingertip position throughout the measurement. Pinch clicks remain disabled, and G cannot enable them until the check is finished or cancelled. At each mark, follow the yellow crosshair shown on the camera preview and hold the index fingertip on its centre until the preview shows at least 15 samples, then press Enter. The crosshair advances after each capture. Each capture uses the coordinate-wise median of up to 30 recent raw mapped points. The application logs expected and measured projection coordinates, Euclidean error in pixels, and sample spread. The completed run reports mean, RMS, and maximum error. Pointer movement remains active during the check, while pinch clicks stay disabled. Press Space to stop pointer movement; press Esc to cancel the accuracy check while leaving pointer movement active.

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

## Phase 6 - Pinch-to-drag (after HW-40 through HW-48 pass)

The `D` shortcut is deliberately locked until the owner records PASS for every pinch-to-click regression test HW-40 through HW-48. After those checks pass, the hardware gate can be cleared in `main.py` and these drag tests can be run. Keep G and D mutually exclusive.

| ID | Test | Procedure | Expected result |
|---|---|---|---|
| HW-82 | Start drag | Arm pointer with P, enable D after the hardware gate is cleared, then make a stable pinch | Left mouse button goes down once; preview reports DRAG ACTIVE |
| HW-83 | Move while dragging | Keep the pinch held and move the fingertip across the projection | Cursor follows the fingertip while the left button remains held |
| HW-84 | End drag | Separate thumb and index until stable release is detected | Left mouse button goes up once; cursor movement remains armed |
| HW-85 | Held pinch | Keep the pinch closed for several seconds | No repeated button-down events |
| HW-86 | Tracking loss | Begin dragging, then move the hand out of view | Left mouse button is released; no stuck drag |
| HW-87 | Projection boundary | Drag beyond the calibrated surface boundary | Left mouse button is released; re-entry does not restart drag until a stable release and fresh pinch |
| HW-88 | Emergency stop | Drag, then press Space and repeat with Ctrl+Shift+F12 | Button is released and pointer/drag are disarmed |
| HW-89 | Palm brake and workflows | Drag, then trigger palm brake; repeat by starting calibration and accuracy check | Button is released in every case |
| HW-90 | Mode exclusion and repeat | Try G while D is active, then disable D and perform a fresh pinch | Click and drag are never active together; fresh drag only begins after an explicit D action and stable release |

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
