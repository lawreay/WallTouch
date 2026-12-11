"""Unit tests for projection calibration math."""

import numpy as np
import pytest

from walltouch.calibration import build_homography, map_point, unmap_point


def test_maps_rectangular_camera_corners_to_output_corners() -> None:
    matrix = build_homography(
        [(100, 50), (500, 50), (500, 350), (100, 350)],
        (800, 600),
    )

    assert map_point((100, 50), matrix) == pytest.approx((0, 0), abs=1e-3)
    assert map_point((500, 50), matrix) == pytest.approx((799, 0), abs=1e-3)
    assert map_point((500, 350), matrix) == pytest.approx((799, 599), abs=1e-3)
    assert map_point((100, 350), matrix) == pytest.approx((0, 599), abs=1e-3)


def test_maps_interior_point() -> None:
    matrix = build_homography(
        [(0, 0), (400, 0), (400, 300), (0, 300)],
        (800, 600),
    )

    assert map_point((200, 150), matrix) == pytest.approx((399.5, 299.5), abs=1e-3)


@pytest.mark.parametrize(
    ("corners", "output_size"),
    [
        ([(0, 0), (1, 1), (2, 2)], (800, 600)),
        ([(0, 0), (10, 0), (10, 10), (0, 0)], (800, 600)),
        ([(0, 0), (10, 10), (10, 0), (0, 10)], (800, 600)),
        ([(0, 0), (1, 0), (2, 0), (3, 0)], (800, 600)),
        ([(0, 0), (10, 0), (10, 10), (0, 10)], (1, 600)),
    ],
)
def test_rejects_invalid_calibration(corners, output_size) -> None:
    with pytest.raises(ValueError):
        build_homography(corners, output_size)


def test_rejects_non_finite_corner() -> None:
    with pytest.raises(ValueError, match="finite"):
        build_homography(
            [(0, 0), (10, 0), (10, 10), (float("nan"), 10)],
            (800, 600),
        )


def test_unmaps_projection_point_back_to_camera_coordinates() -> None:
    matrix = build_homography(
        [(100, 50), (500, 50), (500, 350), (100, 350)],
        (800, 600),
    )
    projection_point = map_point((275, 190), matrix)
    assert unmap_point(projection_point, matrix) == pytest.approx((275, 190), abs=1e-3)


def test_rejects_invalid_inverse_mapping_input() -> None:
    with pytest.raises(ValueError):
        unmap_point((float("nan"), 2), np.eye(3))
    with pytest.raises(ValueError, match="invertible"):
        unmap_point((2, 3), np.zeros((3, 3)))


def test_rejects_invalid_point_and_matrix() -> None:
    with pytest.raises(ValueError):
        map_point((float("inf"), 2), np.eye(3))
    with pytest.raises(ValueError):
        map_point((2, 3), np.eye(2))


@pytest.mark.parametrize(
    "point",
    [(0, 0), (799, 0), (799, 599), (0, 599), (400, 300)],
)
def test_accepts_points_inside_or_on_projection_boundary(point) -> None:
    from walltouch.calibration import is_point_within_output

    assert is_point_within_output(point, (800, 600))


@pytest.mark.parametrize(
    "point",
    [
        (-0.01, 300),
        (800, 300),
        (400, -0.01),
        (400, 600),
        (-1, -1),
        (800, 600),
    ],
)
def test_rejects_points_outside_projection_boundary(point) -> None:
    from walltouch.calibration import is_point_within_output

    assert not is_point_within_output(point, (800, 600))


def test_rejects_non_finite_projection_point() -> None:
    from walltouch.calibration import is_point_within_output

    with pytest.raises(ValueError, match="finite"):
        is_point_within_output((float("nan"), 10), (800, 600))


def test_rejects_invalid_projection_dimensions() -> None:
    from walltouch.calibration import is_point_within_output

    with pytest.raises(ValueError, match="greater than one"):
        is_point_within_output((10, 10), (1, 600))
