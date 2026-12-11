# MediaPipe Tasks Privacy Review

**Review date:** 2026-12-11  
**Pinned Python dependency:** `mediapipe==1.2.3`  
**Status:** Disclosure required; opt-out behaviour not verified.

## Findings

Google's published MediaPipe Tasks Privacy Notice states:

- Task input data, including images and video, is processed on-device and is not sent to Google servers.
- MediaPipe Tasks sends performance and API-utilization metrics to Google.
- The application developer is responsible for obtaining informed consent for Google's processing of those metrics where required by applicable law.

Source: [MediaPipe Tasks Privacy Notice](https://developers.google.com/edge/mediapipe/solutions/privacy) (last modified 2026-06-05).

WallTouch processes camera frames locally and does not add its own analytics, frame uploads, or telemetry. That does **not** mean the complete application has zero network telemetry: the MediaPipe SDK's separate metrics collection must be disclosed.

## Opt-out status

The public Python setup documentation describes installation and task configuration but does not document a telemetry opt-out setting. This review did not inspect or instrument the pinned 1.2.3 wheel at runtime, so it does not establish that no lower-level opt-out exists.

**Do not claim that MediaPipe metrics are disabled.** No WallTouch setting currently disables them, and no supported Python opt-out has been verified.

## Release requirements

Before distributing WallTouch to other users:

1. Present a clear notice before initializing MediaPipe Tasks, explaining that camera frames are processed on-device while SDK performance and usage metrics are sent to Google.
2. Obtain and record an affirmative consent decision where required. Do not treat silence or first launch as consent.
3. Provide a way to decline. If the SDK cannot run without metrics, explain that limitation and do not start the MediaPipe-dependent functionality after refusal.
4. Investigate the exact telemetry behaviour of the pinned Windows Python wheel using a controlled network trace. Record destination domains, request timing, and payload categories without collecting real camera footage or personal data.
5. Reassess this review whenever the MediaPipe version changes.

A firewall rule or undocumented environment variable is not an acceptable substitute for a supported, tested opt-out. Blocking network destinations without identifying their purpose can also break unrelated SDK behaviour.

## Current decision

For local development and the owner's own hardware testing, continue with the README disclosure. Treat a user-facing consent flow and verification of the pinned wheel's actual network behaviour as **release blockers**. Do not advertise WallTouch as telemetry-free.

## Related project policy

- WallTouch must not add its own analytics or telemetry without an explicit product decision.
- Camera frames and calibration samples remain local and are not persisted or transmitted by WallTouch.
- Third-party SDK collection must be described separately from WallTouch's own data handling.
