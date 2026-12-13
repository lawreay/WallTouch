# WallTouch Terms and Conditions

**Version:** 1.0  
**Effective date:** 14 December 2026  
**Project:** WallTouch  
**Source repository:** https://github.com/lawreay/WallTouch

## 1. Experimental software

WallTouch is an experimental, open-source computer-vision application intended to let users interact with a projected computer display using webcam-based hand tracking. It is provided for evaluation and general-purpose interaction. It is not certified for safety-critical, medical, industrial, accessibility-critical, or other high-risk control.

## 2. Acceptable use and user responsibility

You are responsible for:
- Deciding whether WallTouch is suitable for your equipment and environment.
- Keeping the camera, projector, computer, and surrounding area safely positioned.
- Preventing unintended pointer movement or clicks from causing damage, data loss, or unwanted actions.
- Keeping the emergency-stop controls available and stopping use if tracking or input behaves unexpectedly.
- Complying with applicable laws and the licences and terms of third-party components.

Pointer movement and pinch-to-click can control the active Windows desktop. These features are deliberately opt-in. Do not leave the application controlling a desktop unattended.

## 3. Camera processing and privacy

WallTouch processes camera frames locally. WallTouch does not record or upload camera frames, and calibration samples are held in memory rather than persisted by the application.

The MediaPipe Tasks SDK separately sends performance and API-usage metrics to Google. This is third-party SDK behaviour, not WallTouch camera-frame uploading. Review the [MediaPipe Tasks Privacy Notice](https://developers.google.com/edge/mediapipe/solutions/privacy) before use. Do not describe the complete application as telemetry-free.

## 4. Third-party software and model assets

WallTouch uses third-party software and a separately downloaded hand-landmarker model. Those components are not relicensed by WallTouch's MIT licence. Their respective copyright notices, licences, privacy terms, and usage conditions continue to apply. Review those terms before redistributing a packaged copy.

## 5. No warranty

WallTouch is provided "as is", without warranties or guarantees of any kind, to the maximum extent permitted by applicable law. No guarantee is made that hand tracking, calibration, pointer movement, gestures, performance, or availability will be accurate, uninterrupted, secure, or error-free.

## 6. Limitation of liability

To the maximum extent permitted by applicable law, the project contributors are not liable for claims, losses, damages, or other liability arising from use of or inability to use WallTouch. Nothing in these terms excludes liability or rights that cannot legally be excluded under applicable law.

## 7. Licence

WallTouch source code and project documentation are licensed under the MIT License. The full text is available in the repository's [LICENSE file](../LICENSE). The MIT licence permits broad use, modification, and redistribution subject to its conditions. Third-party components remain subject to their own terms.

## 8. Changes

These project terms may be revised as WallTouch develops. The version and effective date at the top identify the current published text. Check the repository for updates.

## 9. Informational notice

These terms are a project-use notice, not a click-through agreement, a record of user consent, or legal advice. If WallTouch is distributed to other users, obtain a jurisdiction-specific legal review and implement the required privacy notice and consent flow before release.
