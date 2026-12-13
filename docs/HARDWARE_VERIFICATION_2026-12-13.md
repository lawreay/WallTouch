# Hardware Verification Record - 2026-12-13

## Scope

The owner reported successful physical testing of the projection-boundary safety changes on the Windows WallTouch setup.

This record captures owner-reported hardware results. It is separate from automated CI and does not claim numeric calibration accuracy, latency, or performance measurements.

## Results

| Test ID | Control / scenario | Result | Evidence |
|---|---|---|---|
| HW-79 | Pointer remains responsive at the inclusive calibrated boundary | PASS | Owner-reported physical test |
| HW-80 | Pointer pauses at its last valid position outside the calibrated surface | PASS | Owner-reported physical test |
| HW-81 | Pinch held outside the surface cannot trigger on re-entry; stable release inside is required | PASS | Owner-reported physical test |

## Notes

- Results were reported by the owner on 2026-12-13.
- These checks validate the boundary-safety change in the owner's physical webcam/projector environment.
- The detailed pinch-to-click regression checklist HW-40 to HW-48 remains outstanding and is still required before implementing drag.
- Quantitative calibration accuracy, end-to-end latency, and sustained performance benchmarks remain outstanding.

## Verification status

**Projection boundary safety: physically verified by owner (HW-79 to HW-81).**

Automated CI status is tracked separately in the corresponding pull requests and workflow runs.
