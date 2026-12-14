"""WallTouch webcam tracking and interactive projection calibration."""

from __future__ import annotations

import argparse
import logging
import time
from collections import deque
from math import isfinite
from pathlib import Path

import cv2

from walltouch.calibration import is_point_within_output, unmap_point
from walltouch.calibration_accuracy import CalibrationAccuracySession
from walltouch.calibration_ui import CORNER_LABELS, CalibrationSession
from walltouch.camera import Camera, CameraError
from walltouch.drag_control import MouseDragController
from walltouch.emergency_gesture import OpenPalmEmergencyStop
from walltouch.gestures import PinchClickDetector
from walltouch.hotkeys import GlobalEmergencyStop
from walltouch.information import draw_information_panel
from walltouch.performance import PerformanceMonitor
from walltouch.pointer import PointerError, WindowsPointer
from walltouch.pointer_control import (
    CalibrationInteractionRestore,
    MouseClickController,
    PointerController,
)
from walltouch.tracking import HandTracker
from walltouch.visualization import PREVIEW_HEADER_HEIGHT, draw_preview

LOGGER = logging.getLogger("walltouch")
WINDOW_NAME = "WallTouch - Hand Tracking"
DRAG_MODE_HARDWARE_GATE_PASSED = False


def pointer_activation_error(
    is_calibrated: bool,
    mapped_point: tuple[float, float] | None,
) -> str | None:
    """Explain why pointer activation cannot proceed in the current frame."""
    if not is_calibrated:
        return "Complete projection calibration before enabling the pointer."
    if mapped_point is None:
        return (
            "No fingertip detected. Move your hand into view, then press P to enable the pointer."
        )
    return None


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line interface."""
    repository_root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(
        description=(
            "Track an index fingertip, calibrate the projection, and move the Windows pointer. "
            "Press C to calibrate, V to check accuracy, P to move, G to click, D to drag, "
            "SPACE, CTRL+SHIFT+F12, or an enabled open-palm brake to stop. "
            "Press H to toggle the palm brake, I for project information, and Q to quit."
        )
    )
    parser.add_argument(
        "--camera-index", type=int, default=0, help="Webcam device index (default: 0)."
    )
    parser.add_argument("--width", type=int, default=1280, help="Requested camera width.")
    parser.add_argument("--height", type=int, default=720, help="Requested camera height.")
    parser.add_argument(
        "--projection-width",
        type=int,
        default=1280,
        help="Virtual projection output width in pixels (default: 1280).",
    )
    parser.add_argument(
        "--projection-height",
        type=int,
        default=720,
        help="Virtual projection output height in pixels (default: 720).",
    )
    parser.add_argument(
        "--pointer-smoothing",
        type=float,
        default=0.35,
        help="Pointer smoothing factor from just above 0 to 1 (default: 0.35).",
    )
    parser.add_argument(
        "--pointer-dead-zone",
        type=float,
        default=4.0,
        help="Minimum desktop movement in pixels before moving (default: 4.0).",
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=repository_root / "models" / "hand_landmarker.task",
        help="Path to the MediaPipe Hand Landmarker .task model.",
    )
    return parser


def run(
    camera: Camera,
    tracker: HandTracker,
    projection_size: tuple[int, int] = (1280, 720),
    pointer_smoothing: float = 0.35,
    pointer_dead_zone: float = 4.0,
) -> None:
    """Run webcam tracking and the interactive calibration workflow."""
    calibration = CalibrationSession(output_size=projection_size)
    frame_dimensions = [0, 0]
    pointer_controller: PointerController | None = None
    pointer_backend: WindowsPointer | None = None
    click_controller: MouseClickController | None = None
    drag_controller: MouseDragController | None = None
    gesture_detector = PinchClickDetector()
    gestures_enabled = False
    drag_enabled = False
    information_page: int | None = None
    performance_monitor = PerformanceMonitor(window_size=30)
    accuracy_session = CalibrationAccuracySession(output_size=projection_size)
    accuracy_samples: deque[tuple[float, float]] = deque(maxlen=30)
    calibration_restore = CalibrationInteractionRestore()
    emergency_gesture = OpenPalmEmergencyStop()
    try:
        emergency_stop = GlobalEmergencyStop()
    except OSError as error:
        emergency_stop = None
        LOGGER.warning("Global emergency-stop shortcut unavailable: %s", error)
    else:
        LOGGER.info("Global emergency stop enabled: Ctrl+Shift+F12.")

    def disarm_interaction() -> None:
        """Stop pointer and gesture input, retrying any pending button release."""
        nonlocal gestures_enabled, drag_enabled
        gestures_enabled = False
        drag_enabled = False
        gesture_detector.reset()
        if pointer_controller is not None:
            pointer_controller.disable()
        if click_controller is not None:
            try:
                click_controller.release()
            except (PointerError, OSError) as error:
                LOGGER.error("Mouse button release failed: %s", error)
        if drag_controller is not None:
            try:
                drag_controller.release()
            except (PointerError, OSError) as error:
                LOGGER.error("Drag release remains pending: %s", error)

    def on_mouse(event: int, x: int, y: int, _flags: int, _parameter: object) -> None:
        """Capture a corner click from the camera image below the preview header."""
        if information_page is not None:
            return
        if event != cv2.EVENT_LBUTTONDOWN or not calibration.collecting:
            return
        camera_y = y - PREVIEW_HEADER_HEIGHT
        if calibration.add_corner((x, camera_y), tuple(frame_dimensions)):
            corner_label = CORNER_LABELS[len(calibration.corners) - 1]
            LOGGER.info(
                "Selected %s corner at camera pixel (%d, %d).",
                corner_label,
                x,
                camera_y,
            )

    try:
        camera.open()
        cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_AUTOSIZE)
        cv2.setMouseCallback(WINDOW_NAME, on_mouse)

        while True:
            if emergency_stop is not None and emergency_stop.poll():
                calibration_restore.cancel()
                accuracy_session.cancel()
                accuracy_samples.clear()
                disarm_interaction()
                LOGGER.warning(
                    "GLOBAL EMERGENCY STOP: pointer and pinch clicks disabled. "
                    "Press P to re-arm pointer movement."
                )

            frame = cv2.flip(camera.read(), 1)
            frame_height, frame_width = frame.shape[:2]
            frame_dimensions[:] = [frame_width, frame_height]

            timestamp_ms = time.perf_counter_ns() // 1_000_000
            hand = tracker.detect_hand(frame, timestamp_ms)
            fingertip = hand.index_tip if hand is not None else None

            current_time = time.perf_counter()
            if emergency_gesture.update(
                hand.is_open_palm if hand is not None else None,
                current_time,
            ):
                calibration_restore.cancel()
                accuracy_session.cancel()
                accuracy_samples.clear()
                disarm_interaction()
                LOGGER.warning(
                    "OPEN-PALM EMERGENCY STOP: pointer and pinch clicks disabled. "
                    "Press P to re-arm pointer movement."
                )

            mapped_point = None
            if calibration.is_calibrated and fingertip is not None:
                camera_point = (fingertip.x * (frame_width - 1), fingertip.y * (frame_height - 1))
                mapped_point = calibration.map(camera_point)
                if not is_point_within_output(mapped_point, projection_size):
                    mapped_point = None

            if click_controller is not None and click_controller.button_may_be_down:
                try:
                    click_controller.release()
                except (PointerError, OSError) as error:
                    LOGGER.error("Mouse button release is still pending: %s", error)
            if drag_controller is not None and (
                mapped_point is None or drag_controller.release_pending and not drag_enabled
            ):
                try:
                    drag_controller.release()
                except (PointerError, OSError) as error:
                    LOGGER.error("Drag release is still pending: %s", error)
                    if drag_enabled:
                        disarm_interaction()

            restored_clicks = calibration_restore.restore_if_ready(
                mapped_point is not None
                and (click_controller is None or not click_controller.button_may_be_down)
            )
            if restored_clicks is not None and pointer_controller is not None:
                pointer_controller.enable()
                gesture_detector.reset()
                gestures_enabled = restored_clicks
                LOGGER.info(
                    "Recalibration complete. Pointer movement restored; pinch clicks %s. "
                    "A stable finger release is required before another click.",
                    "re-armed" if gestures_enabled else "remain disarmed",
                )

            performance = performance_monitor.update(current_time, mapped_point)
            if accuracy_session.active:
                if mapped_point is None:
                    accuracy_samples.clear()
                else:
                    accuracy_samples.append(mapped_point)
            jitter_text = (
                f"{performance.fingertip_jitter_px:.1f} px (hold still)"
                if performance.fingertip_jitter_px is not None
                else "-- (awaiting stable samples)"
            )
            performance_status = f"FPS AVG: {performance.fps:.1f}  |  TIP JITTER: {jitter_text}"

            normalized_pinch_distance = (
                hand.normalized_pinch_distance
                if hand is not None and mapped_point is not None
                else None
            )
            click_intent = gesture_detector.update(
                normalized_pinch_distance,
                enabled=(gestures_enabled or drag_enabled)
                and pointer_controller is not None
                and pointer_controller.enabled,
            )

            if pointer_controller is not None and pointer_controller.enabled:
                try:
                    pointer_controller.update(
                        mapped_point,
                        projection_size,
                        suspended=gestures_enabled and gesture_detector.pointer_suppressed,
                    )
                except (PointerError, ValueError) as error:
                    LOGGER.error("Pointer control stopped: %s", error)
                    disarm_interaction()

            if hand is None and click_controller is not None:
                try:
                    click_controller.release()
                except (PointerError, OSError) as error:
                    LOGGER.error("Mouse button release failed: %s", error)
                    disarm_interaction()
            if drag_enabled and drag_controller is not None:
                try:
                    drag_controller.update(click_intent, gesture_detector.pinched)
                except (PointerError, OSError) as error:
                    LOGGER.error("Pinch drag failed; interaction disabled: %s", error)
                    disarm_interaction()
            if click_intent and click_controller is not None:
                try:
                    click_controller.click()
                    LOGGER.info("Left click generated from a stable pinch.")
                except (PointerError, OSError) as error:
                    LOGGER.error("Mouse click failed; interaction disabled: %s", error)
                    disarm_interaction()

            accuracy_target_camera = None
            if accuracy_session.active:
                target = accuracy_session.current_target
                if target is None:
                    status = "ACCURACY CHECK | no remaining targets"
                else:
                    x_percent, y_percent, expected = target
                    if calibration.homography is not None:
                        accuracy_target_camera = unmap_point(expected, calibration.homography)
                    ready = len(accuracy_samples) >= 15
                    status = (
                        f"ACCURACY {len(accuracy_session.measurements) + 1}/9 | "
                        f"TARGET {x_percent}% X {y_percent}% Y | "
                        f"{min(len(accuracy_samples), 30)}/15 SAMPLES | "
                        + ("ENTER: CAPTURE" if ready else "HOLD FINGERTIP STEADY")
                    )
            elif accuracy_session.is_complete:
                summary = accuracy_session.summary()
                status = (
                    f"ACCURACY DONE | mean {summary.mean_error_px:.1f}px | "
                    f"RMS {summary.rms_error_px:.1f}px | max {summary.max_error_px:.1f}px | "
                    "V: repeat"
                )
            elif calibration.collecting:
                status = (
                    f"CALIBRATION: click {calibration.next_corner_label} corner "
                    f"({len(calibration.corners)}/4) | Enter: finish | R: restart | Esc: cancel"
                )
            elif calibration.is_calibrated:
                status = "CALIBRATED | V: accuracy check | C: recalibrate | R: restart | Q: quit"
            else:
                status = "C: start calibration | Q or ESC: quit"

            if (
                pointer_controller is not None
                and pointer_controller.enabled
                and mapped_point is None
            ):
                pointer_status = (
                    "POINTER ARMED | waiting for hand | DRAG ARMED"
                    if drag_enabled
                    else "POINTER ARMED | waiting for hand | CLICKS ARMED"
                    if gestures_enabled
                    else "POINTER ARMED | waiting for hand | G: enable clicks"
                )
            elif pointer_controller is not None and pointer_controller.enabled:
                if drag_enabled and gesture_detector.pinched:
                    pointer_status = "DRAG ACTIVE | PINCH HELD | D: disable drag"
                elif drag_enabled and gesture_detector.awaiting_release:
                    pointer_status = "DRAG ARMED | release fingers to re-arm"
                elif drag_enabled:
                    pointer_status = "DRAG ARMED | D: disable drag | G: click mode | SPACE: stop"
                elif gestures_enabled and gesture_detector.awaiting_release:
                    pointer_status = "CLICKS ARMED | release fingers to re-arm"
                elif gestures_enabled and gesture_detector.pinched:
                    pointer_status = "CLICKS ARMED | PINCH HELD"
                elif gestures_enabled:
                    pointer_status = "CLICKS ARMED | G: disable clicks | D: drag mode | SPACE: stop"
                else:
                    pointer_status = "POINTER ACTIVE | G: enable clicks | D: enable drag | SPACE: stop"
            elif not calibration.is_calibrated:
                pointer_status = "POINTER OFF | calibrate first"
            elif mapped_point is None:
                pointer_status = "POINTER OFF | show hand, then press P"
            else:
                pointer_status = "POINTER OFF | P: enable"
            pointer_status = (
                f"{pointer_status} | PALM BRAKE: "
                f"{'ON' if emergency_gesture.enabled else 'OFF'}"
                " | H TO TOGGLE"
            )
            preview = draw_preview(
                frame,
                fingertip,
                performance.fps,
                calibration_corners=calibration.corners,
                calibration_status=status,
                pointer_status=pointer_status,
                mapped_point=mapped_point,
                output_size=projection_size,
                performance_status=performance_status,
                accuracy_target_camera=accuracy_target_camera,
            )
            if information_page is not None:
                preview = draw_information_panel(preview, information_page)
            cv2.imshow(WINDOW_NAME, preview)

            key = cv2.waitKey(1) & 0xFF
            if ord("A") <= key <= ord("Z"):
                key = ord(chr(key).lower())

            if information_page is not None:
                if key in (ord("i"), 27):
                    information_page = None
                elif key in (ord("1"), ord("2"), ord("3")):
                    information_page = int(chr(key)) - 1
                continue

            if key == ord("i"):
                calibration_restore.cancel()
                if accuracy_session.active:
                    accuracy_session.cancel()
                    accuracy_samples.clear()
                disarm_interaction()
                information_page = 0
                LOGGER.info("Information panel opened. Pointer and pinch input are disabled.")
            elif key == ord("h"):
                next_enabled = not emergency_gesture.enabled
                current_palm = hand.is_open_palm if hand is not None else None
                emergency_gesture.set_enabled(next_enabled, current_palm)
                LOGGER.warning(
                    "PALM BRAKE %s. %s",
                    "ENABLED" if next_enabled else "DISABLED",
                    "Close and reopen the hand before it can trigger."
                    if next_enabled and current_palm is True
                    else "Keyboard and Space emergency stops remain active.",
                )
            elif key == ord("c"):
                if not calibration.collecting:
                    calibration_restore.capture(
                        pointer_enabled=(
                            pointer_controller is not None and pointer_controller.enabled
                        ),
                        clicks_enabled=gestures_enabled,
                    )
                disarm_interaction()
                accuracy_session.cancel()
                accuracy_samples.clear()
                calibration.begin()
                LOGGER.info("Calibration started. Click the four surface corners in order.")
            elif key == ord("r"):
                if not calibration.collecting:
                    calibration_restore.capture(
                        pointer_enabled=(
                            pointer_controller is not None and pointer_controller.enabled
                        ),
                        clicks_enabled=gestures_enabled,
                    )
                disarm_interaction()
                accuracy_session.cancel()
                accuracy_samples.clear()
                calibration.restart()
                LOGGER.info("Calibration corner selection restarted.")
            elif key in (10, 13) and accuracy_session.active:
                try:
                    measurement = accuracy_session.capture(tuple(accuracy_samples))
                    accuracy_samples.clear()
                    LOGGER.info(
                        "Accuracy target %d/9 (X %d%%, Y %d%%): "
                        "expected (%.1f, %.1f), measured (%.1f, %.1f), "
                        "error %.1f px, sample spread %.1f px from %d samples.",
                        measurement.target_number,
                        measurement.target_x_percent,
                        measurement.target_y_percent,
                        measurement.expected_point[0],
                        measurement.expected_point[1],
                        measurement.measured_point[0],
                        measurement.measured_point[1],
                        measurement.error_px,
                        measurement.sample_spread_px,
                        measurement.sample_count,
                    )
                    if accuracy_session.is_complete:
                        summary = accuracy_session.summary()
                        LOGGER.info(
                            "Calibration accuracy complete: mean %.1f px, "
                            "RMS %.1f px, max %.1f px.",
                            summary.mean_error_px,
                            summary.rms_error_px,
                            summary.max_error_px,
                        )
                except ValueError as error:
                    LOGGER.warning("%s", error)
            elif key in (10, 13) and calibration.collecting:
                try:
                    calibration.complete()
                    calibration_restore.calibration_completed()
                    if calibration_restore.pending:
                        LOGGER.info(
                            "Calibration completed. Previous pointer/click state will be "
                            "restored when a fingertip is visible."
                        )
                    else:
                        LOGGER.info(
                            "Calibration completed. Pointer movement remains disabled."
                        )
                except ValueError as error:
                    LOGGER.warning("%s", error)
            elif key == ord("v"):
                calibration_restore.cancel()
                if not calibration.is_calibrated:
                    LOGGER.warning(
                        "Complete projection calibration before starting an accuracy check."
                    )
                elif accuracy_session.active:
                    LOGGER.warning(
                        "Accuracy check already active. Press Enter to capture or Esc to cancel."
                    )
                else:
                    disarm_interaction()
                    if (
                        click_controller is not None and click_controller.button_may_be_down
                    ) or (drag_controller is not None and drag_controller.release_pending):
                        LOGGER.error(
                            "Cannot start accuracy check while a mouse-button release is pending."
                        )
                        continue
                    try:
                        if pointer_controller is None:
                            pointer_backend = WindowsPointer()
                            pointer_controller = PointerController(
                                pointer_backend,
                                smoothing=pointer_smoothing,
                                dead_zone=pointer_dead_zone,
                            )
                            click_controller = MouseClickController(pointer_backend)
                            drag_controller = MouseDragController(pointer_backend)
                        pointer_controller.enable()
                        gesture_detector.reset()
                        gestures_enabled = False
                        accuracy_session.start()
                        accuracy_samples.clear()
                        LOGGER.info(
                            "ACCURACY CHECK STARTED. POINTER MOVEMENT IS ENABLED; "
                            "PINCH CLICKS REMAIN DISABLED. Press SPACE to stop the pointer."
                        )
                    except PointerError as error:
                        LOGGER.error(
                            "Could not activate pointer/clicks for accuracy check: %s", error
                        )
                        disarm_interaction()
            elif key == ord("p"):
                calibration_restore.cancel()
                if accuracy_session.active:
                    accuracy_session.cancel()
                    accuracy_samples.clear()
                    LOGGER.info(
                        "Accuracy check cancelled by pointer activation request."
                    )
                activation_error = pointer_activation_error(
                    calibration.is_calibrated,
                    mapped_point,
                )
                if activation_error is not None:
                    LOGGER.warning("%s", activation_error)
                    continue
                try:
                    if pointer_controller is None:
                        pointer_backend = WindowsPointer()
                        pointer_controller = PointerController(
                            pointer_backend,
                            smoothing=pointer_smoothing,
                            dead_zone=pointer_dead_zone,
                        )
                        click_controller = MouseClickController(pointer_backend)
                        drag_controller = MouseDragController(pointer_backend)
                    drag_enabled = False
                    if drag_controller is not None:
                        drag_controller.release()
                    pointer_controller.enable()
                    gesture_detector.reset()
                    gestures_enabled = False
                    LOGGER.warning(
                        "DESKTOP POINTER ENABLED. Press SPACE immediately to stop movement."
                    )
                except PointerError as error:
                    LOGGER.error("%s", error)
            elif key == ord("g"):
                if accuracy_session.active:
                    LOGGER.warning(
                        "Finish or cancel the accuracy check before enabling pinch clicks."
                    )
                elif pointer_controller is None or not pointer_controller.enabled:
                    LOGGER.warning("Enable pointer movement with P before arming clicks.")
                else:
                    gestures_enabled = not gestures_enabled
                    if gestures_enabled:
                        drag_enabled = False
                        if drag_controller is not None:
                            try:
                                drag_controller.release()
                            except (PointerError, OSError) as error:
                                LOGGER.error("Drag release failed: %s", error)
                                disarm_interaction()
                    gesture_detector.reset()
                    if not gestures_enabled and click_controller is not None:
                        try:
                            click_controller.release()
                        except (PointerError, OSError) as error:
                            LOGGER.error("Mouse button release failed: %s", error)
                            disarm_interaction()
                    LOGGER.warning(
                        "PINCH CLICKS %s.",
                        "ENABLED" if gestures_enabled else "DISABLED",
                    )
            elif key == ord("d"):
                if not DRAG_MODE_HARDWARE_GATE_PASSED:
                    LOGGER.warning(
                        "Pinch-to-drag is implemented but locked until hardware checks "
                        "HW-40 through HW-48 pass. Pinch-to-click remains available."
                    )
                elif accuracy_session.active:
                    LOGGER.warning("Finish or cancel the accuracy check before enabling drag.")
                elif pointer_controller is None or not pointer_controller.enabled:
                    LOGGER.warning("Enable pointer movement with P before arming drag.")
                else:
                    drag_enabled = not drag_enabled
                    if drag_enabled:
                        gestures_enabled = False
                        if click_controller is not None:
                            try:
                                click_controller.release()
                            except (PointerError, OSError) as error:
                                LOGGER.error("Click release failed: %s", error)
                                disarm_interaction()
                    gesture_detector.reset()
                    if not drag_enabled and drag_controller is not None:
                        try:
                            drag_controller.release()
                        except (PointerError, OSError) as error:
                            LOGGER.error("Drag release failed: %s", error)
                            disarm_interaction()
                    LOGGER.warning("PINCH DRAG %s.", "ENABLED" if drag_enabled else "DISABLED")
            elif key == ord(" "):
                calibration_restore.cancel()
                disarm_interaction()
                LOGGER.info("Desktop pointer and click/drag input disabled.")
            elif key == 27 and accuracy_session.active:
                accuracy_session.cancel()
                accuracy_samples.clear()
                LOGGER.info("Calibration accuracy check cancelled.")
            elif key == 27 and calibration.collecting:
                calibration_restore.cancel()
                disarm_interaction()
                calibration.cancel()
                LOGGER.info("Calibration cancelled.")
            elif key in (ord("q"), 27):
                calibration_restore.cancel()
                disarm_interaction()
                break
    finally:
        disarm_interaction()
        camera.release()
        tracker.close()
        cv2.destroyAllWindows()


def main() -> int:
    """Application entry point."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = build_parser().parse_args()

    if args.camera_index < 0:
        LOGGER.error("Camera index must be zero or greater.")
        return 2
    if args.width <= 0 or args.height <= 0:
        LOGGER.error("Camera width and height must be positive.")
        return 2
    if args.projection_width <= 1 or args.projection_height <= 1:
        LOGGER.error("Projection width and height must both be greater than one.")
        return 2
    if not 0.0 < args.pointer_smoothing <= 1.0:
        LOGGER.error("--pointer-smoothing must be greater than zero and at most one.")
        return 2
    if not isfinite(args.pointer_dead_zone) or args.pointer_dead_zone < 0.0:
        LOGGER.error("--pointer-dead-zone must be a finite, non-negative number.")
        return 2

    camera = Camera(args.camera_index, args.width, args.height)
    try:
        tracker = HandTracker(args.model)
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        LOGGER.error("%s", error)
        return 1

    try:
        run(
            camera,
            tracker,
            (args.projection_width, args.projection_height),
            args.pointer_smoothing,
            args.pointer_dead_zone,
        )
    except CameraError as error:
        LOGGER.error("%s", error)
        return 1
    except KeyboardInterrupt:
        LOGGER.info("Interrupted by user.")
    finally:
        camera.release()
        cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
