# ADR-0004 - Nine-point calibration accuracy check

- Status: Accepted for Phase 5
- Date: 2026-12-04

## Context

The four-corner homography is covered by unit tests for corner and interior coordinate mapping. Those tests do not establish real-camera accuracy across the projected surface. WallTouch needs a repeatable hardware measurement before pointer sensitivity or filtering defaults are tuned.

## Decision

1. Add an opt-in accuracy workflow, started with V after calibration.
2. Measure a 3×3 grid at 10%, 50%, and 90% of each projected axis, captured in row-major order.
3. Ask the user to mark the nine physical reference positions on the projection surface and hold the fingertip at each mark.
4. Capture the coordinate-wise median of up to 30 recent raw mapped points; require at least 15 samples.
5. Report each target's expected and measured coordinates, Euclidean error, and sample spread. After all nine points, report mean, RMS, and maximum error.
6. Measure before pointer smoothing and dead-zone filtering. Do not define a pass/fail threshold until baseline results are available.
7. Keep results in memory and console logs only. Do not write camera frames or coordinate samples to disk or transmit them.

## Consequences

- The workflow makes calibration mapping error measurable on the actual camera/projector setup without adding dependencies.
- The result includes landmark noise and physical fingertip placement error; it is not a pure homography-only measurement or end-to-end cursor measurement.
- The user must mark a repeatable 3×3 reference grid on the projected surface.
- Pixel errors depend on the configured projection dimensions, so record those dimensions with each hardware test.
- The workflow does not tune pointer sensitivity. Sensitivity adjustment remains deferred.

## Alternatives considered

- Relying only on unit tests was rejected because synthetic points cannot characterize camera placement, projection geometry, or hand-landmark noise.
- Judging cursor alignment by eye was rejected because it does not produce repeatable numeric results.
- Persisting test samples was rejected because console output is sufficient for the current local hardware-validation task and avoids collecting unnecessary user data.
