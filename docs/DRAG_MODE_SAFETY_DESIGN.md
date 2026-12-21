# Drag Mode Safety Design

## Status

Runtime controller and application integration are implemented on `feature/pinch-to-drag`. The `D` shortcut remains locked by `DRAG_MODE_HARDWARE_GATE_PASSED = False` until the owner reports physical PASS results for HW-40 through HW-48. Automated tests cannot establish reliable pinch behaviour in the actual camera and projection environment.

## User interaction

The existing pointer and click controls remain unchanged:

- `P`: arm pointer movement.
- `G`: arm pinch-to-click.
- `Space`: stop and release interaction.
- `Ctrl+Shift+F12`: global emergency stop.
- `H`: toggle the open-palm brake.

The drag control is implemented but remains unavailable until the hardware gate is cleared:

- `D`: arm or disarm pinch-to-drag, only while pointer movement is enabled.
- Drag mode and click mode are mutually exclusive. Enabling D disables G; enabling G disables D.
- Drag is disabled by default and is never restored automatically after an emergency stop.
- A stable pinch presses and holds the left mouse button. Pointer movement continues while the pinch is held.
- A stable release releases the left mouse button.
- A partial pinch must not press the button. A held pinch must not generate repeated button-down events.

## Safety lifecycle

`MouseDragController` in `drag_control.py` owns drag-button state. It exposes active and pending-release state and is isolated from camera and gesture recognition.

The button is released when any of these occurs:

1. The hand or fingertip tracking is lost.
2. The mapped fingertip leaves the calibrated output surface.
3. Drag mode is disabled or click mode is enabled.
4. Pointer movement is disarmed by Space or Ctrl+Shift+F12.
5. The palm brake triggers.
6. Calibration starts or restarts.
7. An accuracy check starts.
8. Pointer movement or gesture processing raises an error.
9. The application exits or is interrupted.

If release fails, retain a pending-release state and retry on subsequent processing-loop iterations. Do not accept a new drag press while release remains pending. A failed press must still attempt a release because the operating system may have accepted the press even when the call reports failure.

Tracking loss or leaving the output boundary must reset the gesture detector so a pinch held through re-entry cannot start a drag. Require a stable release inside the calibrated surface before another pinch can begin.

## State and input rules

- Drag mode may only be enabled after calibration, with pointer movement enabled, and while no accuracy check is active.
- The gesture detector is active in exactly one mode: click or drag.
- Click mode may continue suppressing pointer movement during pinch. Drag mode must not suppress pointer movement while the button is held.
- Disabling drag must release the button before returning to idle.
- Switching between G and D must release any potentially held button and reset gesture state.
- The global and local emergency stops remain independent of the selected interaction mode.
- No drag state is restored after recalibration or emergency stop without an explicit D action.

## Required automated coverage

Automated coverage now includes:

- Stable pinch causes exactly one button-down.
- Continuing to hold pinch causes no additional button-down.
- Pointer movement remains enabled while dragging.
- Stable release causes exactly one button-up.
- Partial pinch does not press the button.
- Tracking loss and out-of-bounds input release the button and require a fresh release before another drag.
- Space, global emergency stop, palm brake, calibration, accuracy-check activation, and shutdown release the button.
- G and D are mutually exclusive.
- Disabling D releases the button.
- Failed button-down attempts still attempt button-up.
- Failed button-up remains pending, is retried, and blocks new drag presses.
- A drag failure disarms interaction without preventing later emergency release attempts.

## Hardware verification after implementation

Add dedicated hardware cases after the implementation and automated tests are complete:

- Stable pinch begins one drag.
- Cursor follows fingertip while the pinch is held.
- Stable release ends the drag.
- Holding a pinch does not repeatedly press the button.
- Tracking loss releases the button.
- Leaving the calibrated surface releases the button.
- Space and Ctrl+Shift+F12 release the button.
- Palm brake releases the button.
- Calibration restart and accuracy-check activation release the button.
- Releasing and pinching again starts a new drag.
- Click and drag modes cannot be active together.
- No drag starts from a partial pinch or from a pinch held through tracking loss/boundary re-entry.

## Explicit non-goals

This change does not add sensitivity controls, configurable gestures, right-button dragging, multi-touch, or automatic drag-state restoration. Those features are outside the drag MVP.
