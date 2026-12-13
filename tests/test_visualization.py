"""Tests for the OpenCV preview renderer."""

import numpy as np

from walltouch.tracking import FingerPoint
from walltouch.information import INFO_PAGES, draw_information_panel
from walltouch.visualization import PREVIEW_HEADER_HEIGHT, draw_preview


def test_preview_adds_status_header_without_modifying_frame() -> None:
    frame = np.zeros((120, 160, 3), dtype=np.uint8)

    preview = draw_preview(frame, None, 25.0)

    assert preview.shape == (120 + PREVIEW_HEADER_HEIGHT, 160, 3)
    assert not np.shares_memory(preview, frame)
    assert np.array_equal(preview[PREVIEW_HEADER_HEIGHT:], frame)
    assert np.any(preview[:PREVIEW_HEADER_HEIGHT] != 0)


def test_preview_renders_detected_fingertip() -> None:
    frame = np.zeros((120, 160, 3), dtype=np.uint8)

    preview = draw_preview(frame, FingerPoint(0.5, 0.5, 0.0), 25.0)

    assert preview.shape == (120 + PREVIEW_HEADER_HEIGHT, 160, 3)
    assert np.any(preview != 0)


def test_preview_renders_calibration_corners_and_mapped_point() -> None:
    frame = np.zeros((480, 640, 3), dtype=np.uint8)

    preview = draw_preview(
        frame,
        FingerPoint(0.5, 0.5, 0.0),
        25.0,
        calibration_corners=[(20, 20), (600, 20), (600, 450), (20, 450)],
        calibration_status="CALIBRATED",
        pointer_status="POINTER ACTIVE",
        mapped_point=(400, 300),
        output_size=(800, 600),
    )

    assert preview.shape == (480 + PREVIEW_HEADER_HEIGHT, 640, 3)
    assert np.any(preview != 0)


def test_preview_renders_accuracy_target_crosshair() -> None:
    frame = np.zeros((120, 160, 3), dtype=np.uint8)

    preview = draw_preview(
        frame,
        FingerPoint(0.5, 0.5, 0.0),
        25.0,
        accuracy_target_camera=(80.0, 60.0),
    )

    target_pixel = preview[PREVIEW_HEADER_HEIGHT + 60, 80]
    assert tuple(target_pixel) == (0, 215, 255)



def test_information_panel_contains_three_expected_pages() -> None:
    assert [page.title for page in INFO_PAGES] == [
        "ABOUT & CREDITS",
        "LICENCE & COPYRIGHT",
        "TERMS & CONDITIONS",
    ]


def test_information_panel_renders_without_mutating_preview() -> None:
    preview = np.zeros((612, 800, 3), dtype=np.uint8)

    panel = draw_information_panel(preview, 0)

    assert panel.shape == preview.shape
    assert not np.shares_memory(panel, preview)
    assert np.any(panel != preview)


def test_information_panel_clamps_invalid_page_index() -> None:
    preview = np.zeros((612, 800, 3), dtype=np.uint8)

    last_page = draw_information_panel(preview, 999)
    expected_last_page = draw_information_panel(preview, 2)

    assert np.array_equal(last_page, expected_last_page)


def test_information_panel_rejects_non_bgr_input() -> None:
    preview = np.zeros((100, 100), dtype=np.uint8)

    try:
        draw_information_panel(preview, 0)
    except ValueError as error:
        assert "three-channel BGR" in str(error)
    else:
        raise AssertionError("Expected a ValueError for a non-BGR preview.")
