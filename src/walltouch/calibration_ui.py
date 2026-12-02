"""State management for the interactive four-corner calibration workflow."""

from __future__ import annotations

from dataclasses import dataclass, field

from numpy.typing import NDArray

from walltouch.calibration import Homography, Point2D, build_homography, map_point

CORNER_LABELS = ("top-left", "top-right", "bottom-right", "bottom-left")


@dataclass
class CalibrationSession:
    """Collect ordered camera points and activate their perspective transform."""

    output_size: tuple[int, int]
    corners: list[Point2D] = field(default_factory=list)
    homography: Homography | None = None
    collecting: bool = False

    @property
    def next_corner_label(self) -> str | None:
        """Return the next corner the user should select."""
        if not self.collecting or len(self.corners) >= len(CORNER_LABELS):
            return None
        return CORNER_LABELS[len(self.corners)]

    @property
    def is_calibrated(self) -> bool:
        """Whether a valid transform has been activated."""
        return self.homography is not None

    def begin(self) -> None:
        """Start a fresh calibration and discard any previous transform."""
        self.corners.clear()
        self.homography = None
        self.collecting = True

    def add_corner(self, point: Point2D, frame_size: tuple[int, int]) -> bool:
        """Add a selected camera pixel if collection is active and in bounds."""
        if not self.collecting or len(self.corners) >= len(CORNER_LABELS):
            return False

        width, height = frame_size
        x, y = point
        if width <= 0 or height <= 0 or not (0 <= x < width and 0 <= y < height):
            return False

        self.corners.append((float(x), float(y)))
        return True

    def complete(self) -> Homography:
        """Validate the four selected points and activate the transform."""
        if len(self.corners) != len(CORNER_LABELS):
            raise ValueError("Select all four projection corners before pressing Enter.")

        matrix = build_homography(self.corners, self.output_size)
        self.homography = matrix
        self.collecting = False
        return matrix

    def restart(self) -> None:
        """Restart corner collection, discarding all previous selections."""
        self.begin()

    def cancel(self) -> None:
        """Cancel calibration and discard all selected points and transforms."""
        self.corners.clear()
        self.homography = None
        self.collecting = False

    def map(self, point: Point2D) -> Point2D | None:
        """Map a camera point when calibration has been completed."""
        if self.homography is None:
            return None
        return map_point(point, self.homography)
