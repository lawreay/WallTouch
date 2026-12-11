"""Camera-to-projection coordinate calibration utilities."""

from __future__ import annotations

from collections.abc import Sequence

import cv2
import numpy as np
from numpy.typing import NDArray

Point2D = tuple[float, float]
Homography = NDArray[np.float64]


def build_homography(
    camera_corners: Sequence[Point2D],
    output_size: tuple[int, int],
) -> Homography:
    """Build a transform from ordered camera corners to a rectangular output.

    Corner order must be top-left, top-right, bottom-right, bottom-left
    as viewed in the camera image. Coordinates are camera-frame pixels.
    output_size is (width, height).
    """
    if len(camera_corners) != 4:
        raise ValueError("Calibration requires exactly four ordered corners.")

    width, height = output_size
    if width <= 1 or height <= 1:
        raise ValueError("Output width and height must both be greater than one.")

    points = np.asarray(camera_corners, dtype=np.float32)
    if points.shape != (4, 2) or not np.isfinite(points).all():
        raise ValueError("Calibration corners must contain four finite 2D points.")

    if len(np.unique(points, axis=0)) != 4:
        raise ValueError("Calibration corners must be distinct.")

    if not cv2.isContourConvex(points.reshape((-1, 1, 2))):
        raise ValueError("Calibration corners must form a convex quadrilateral.")

    area = abs(float(cv2.contourArea(points)))
    if area < 1.0:
        raise ValueError("Calibration quadrilateral is too small.")

    destination = np.asarray(
        [
            (0.0, 0.0),
            (float(width - 1), 0.0),
            (float(width - 1), float(height - 1)),
            (0.0, float(height - 1)),
        ],
        dtype=np.float32,
    )
    matrix = cv2.getPerspectiveTransform(points, destination).astype(np.float64)

    if not np.isfinite(matrix).all() or abs(float(np.linalg.det(matrix))) < 1e-12:
        raise ValueError("Calibration points produce an invalid perspective transform.")

    return matrix


def map_point(point: Point2D, homography: Homography) -> Point2D:
    """Map one camera-frame pixel coordinate into projection coordinates."""
    coordinates = np.asarray(point, dtype=np.float64)
    matrix = np.asarray(homography, dtype=np.float64)

    if coordinates.shape != (2,) or not np.isfinite(coordinates).all():
        raise ValueError("Point must contain two finite coordinates.")
    if matrix.shape != (3, 3) or not np.isfinite(matrix).all():
        raise ValueError("Homography must be a finite 3x3 matrix.")

    source = coordinates.astype(np.float32).reshape((1, 1, 2))
    mapped = cv2.perspectiveTransform(source, matrix.astype(np.float64))[0, 0]

    if not np.isfinite(mapped).all():
        raise ValueError("Point could not be mapped using this homography.")

    return float(mapped[0]), float(mapped[1])



def is_point_within_output(point: Point2D, output_size: tuple[int, int]) -> bool:
    """Return whether a mapped point lies inside the calibrated output rectangle.

    The rectangle includes its four edges. Points outside it must be rejected
    by the interaction loop before pointer movement or gesture recognition.
    """
    coordinates = np.asarray(point, dtype=np.float64)
    width, height = output_size

    if width <= 1 or height <= 1:
        raise ValueError("Output width and height must both be greater than one.")
    if coordinates.shape != (2,) or not np.isfinite(coordinates).all():
        raise ValueError("Point must contain two finite coordinates.")

    x, y = float(coordinates[0]), float(coordinates[1])
    return 0.0 <= x <= width - 1 and 0.0 <= y <= height - 1


def unmap_point(point: Point2D, homography: Homography) -> Point2D:
    """Map one projection coordinate back into the calibrated camera frame."""
    coordinates = np.asarray(point, dtype=np.float64)
    matrix = np.asarray(homography, dtype=np.float64)

    if coordinates.shape != (2,) or not np.isfinite(coordinates).all():
        raise ValueError("Point must contain two finite coordinates.")
    if matrix.shape != (3, 3) or not np.isfinite(matrix).all():
        raise ValueError("Homography must be a finite 3x3 matrix.")
    if abs(float(np.linalg.det(matrix))) < 1e-12:
        raise ValueError("Homography must be invertible.")

    inverse = np.linalg.inv(matrix)
    source = coordinates.astype(np.float32).reshape((1, 1, 2))
    mapped = cv2.perspectiveTransform(source, inverse)[0, 0]
    if not np.isfinite(mapped).all():
        raise ValueError("Point could not be mapped using the inverse homography.")
    return float(mapped[0]), float(mapped[1])
