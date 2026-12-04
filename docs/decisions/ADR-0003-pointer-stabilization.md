# ADR-0003 - Pointer stabilization and pinch cursor hold

- Status: Accepted; owner-reported hardware validation passed (HW-55 to HW-59, 2026-12-04)
- Date: 2026-12-03

## Context

The owner observed visible cursor shaking and cursor movement while closing the thumb and index finger to click. Raw mapped fingertip variation also increased when room lighting changed. These symptoms can come from isolated landmark spikes, ordinary landmark noise, finger-pose changes during pinch, or upstream tracking degradation.

## Decision

1. Apply a three-sample coordinate median before the existing exponential pointer smoothing. This rejects isolated one-frame spikes without adding a dependency.
2. Use a 4-pixel default desktop movement dead zone to suppress tiny residual movements.
3. Pause pointer updates while the pinch detector is confirming a pinch and while a pinch remains held. Preserve the cursor position and filter history, then resume after the pinch state clears.
4. Keep the raw mapped fingertip jitter diagnostic. Do not present filtered cursor movement as proof that hand tracking is stable.
5. Do not change MediaPipe confidence thresholds or add automatic exposure/lighting controls without evidence from repeatable camera tests.

## Consequences

- The median filter adds a small amount of temporal filtering and can slightly soften very fast movement.
- The dead zone may suppress intentional movements smaller than four desktop pixels.
- Cursor hold prevents finger closure from shifting the cursor during a click and remains active after tracking loss until a stable release is observed; it does not solve inaccurate or missing landmarks.
- Lighting-induced tracking degradation remains an upstream limitation and must be measured on the actual camera.
- The owner reported HW-55 through HW-59 passed on 2026-12-04. This is qualitative validation; no numeric jitter or latency measurements were supplied.

## Alternatives considered

- Increasing exponential smoothing alone was rejected because it increases lag and does not specifically reject isolated spikes.
- A more complex adaptive filter was deferred until the simpler median-plus-existing-smoothing approach is measured.
- Changing MediaPipe confidence thresholds was rejected because lower or higher thresholds can trade missed detections for false positives and must be tuned from actual samples.
