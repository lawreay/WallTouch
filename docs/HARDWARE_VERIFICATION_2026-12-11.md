# Hardware Verification Record - 2026-12-11

## Scope

The owner reported successful physical testing of the recently merged emergency-stop controls on the Windows WallTouch setup.

This record captures owner-reported hardware results. It is not a substitute for automated CI, and it does not claim numeric latency, calibration accuracy, or performance measurements.

## Results

| Test ID | Control / scenario | Result | Evidence |
|---|---|---|---|
| HW-73 | Global Ctrl+Shift+F12 stop while another application has focus | PASS | Owner-reported physical test |
| HW-74 | Emergency stop releases a potentially held mouse button | PASS | Owner-reported physical test |
| HW-75 | Global stop is one-shot and requires a fresh action to re-arm | PASS | Owner-reported physical test |
| HW-76 | H disables the palm brake and an open palm does not stop interaction | PASS | Owner-reported physical test |
| HW-77 | H re-enables the palm brake and a fresh open-palm hold stops interaction | PASS | Owner-reported physical test |
| HW-78 | Re-enabling while the palm is already open does not trigger until a closed-hand release and fresh open-palm hold | PASS | Owner-reported physical test |
| Regression | Space emergency stop | PASS | Owner-reported physical test |
| Regression | Pointer can be re-armed and normal operation resumes after stopping | PASS | Owner-reported physical test |

## Notes

- The palm brake defaults to ON.
- H toggles only the open-palm emergency gesture.
- Space and Ctrl+Shift+F12 remain available regardless of the palm-brake setting.
- The global keyboard chord was tested while another application had focus.
- These results were reported by the owner on 2026-12-11.
- The open-palm gesture's broader false-positive and missed-detection characterization across different camera placements and lighting conditions remains a separate validation activity.
- Quantitative calibration accuracy, end-to-end latency, and sustained performance benchmarks remain outstanding.

## Verification status

**Emergency-stop controls: physically verified by owner.**

Automated CI status is tracked separately in the corresponding pull requests and workflow runs.
