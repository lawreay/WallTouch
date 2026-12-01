"""WallTouch Phase 1 webcam and fingertip tracking application."""

from __future__ import annotations

import argparse
import logging
import time
from pathlib import Path

import cv2

from walltouch.camera import Camera, CameraError
from walltouch.tracking import HandTracker
from walltouch.visualization import draw_preview

LOGGER = logging.getLogger("walltouch")


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line interface."""
    repository_root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(
        description="Track an index fingertip from a webcam. Press Q or ESC to quit."
    )
    parser.add_argument(
        "--camera-index", type=int, default=0, help="Webcam device index (default: 0)."
    )
    parser.add_argument("--width", type=int, default=1280, help="Requested camera width.")
    parser.add_argument("--height", type=int, default=720, help="Requested camera height.")
    parser.add_argument(
        "--model",
        type=Path,
        default=repository_root / "models" / "hand_landmarker.task",
        help="Path to the MediaPipe Hand Landmarker .task model.",
    )
    return parser


def run(camera: Camera, tracker: HandTracker) -> None:
    """Run the live camera, detection, and preview loop."""
    previous_frame_time = time.perf_counter()

    try:
        camera.open()
        while True:
            frame = camera.read()
            # Mirror the preview so movement feels natural to the person in front
            # of the camera. Detection and displayed coordinates use this same frame.
            frame = cv2.flip(frame, 1)
            timestamp_ms = time.perf_counter_ns() // 1_000_000
            fingertip = tracker.detect(frame, timestamp_ms)

            current_time = time.perf_counter()
            elapsed = current_time - previous_frame_time
            previous_frame_time = current_time
            fps = 1.0 / elapsed if elapsed > 0 else 0.0

            preview = draw_preview(frame, fingertip, fps)
            cv2.imshow("WallTouch - Hand Tracking", preview)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
    finally:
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

    camera = Camera(args.camera_index, args.width, args.height)
    try:
        tracker = HandTracker(args.model)
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        LOGGER.error("%s", error)
        return 1

    try:
        run(camera, tracker)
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
