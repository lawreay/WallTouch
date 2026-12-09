"""Unit tests for MediaPipe landmark result handling."""

from types import SimpleNamespace

from walltouch.tracking import (
    INDEX_FINGER_TIP,
    INDEX_FINGER_MCP,
    MIDDLE_FINGER_MCP,
    THUMB_TIP,
    THUMB_IP,
    WRIST,
    extract_hand_observation,
    extract_index_fingertip,
)


def make_landmarks() -> list[SimpleNamespace]:
    landmarks = [SimpleNamespace(x=0.0, y=0.0, z=0.0) for _ in range(21)]
    landmarks[WRIST] = SimpleNamespace(x=0.0, y=0.0, z=0.0)
    landmarks[MIDDLE_FINGER_MCP] = SimpleNamespace(x=0.0, y=0.5, z=0.0)
    landmarks[THUMB_TIP] = SimpleNamespace(x=0.1, y=0.2, z=-0.1)
    landmarks[INDEX_FINGER_TIP] = SimpleNamespace(x=0.2, y=0.2, z=-0.1)
    return landmarks


def test_extracts_index_fingertip_from_first_hand() -> None:
    result = SimpleNamespace(hand_landmarks=[make_landmarks()])

    point = extract_index_fingertip(result)

    assert point is not None
    assert point.x == 0.2
    assert point.y == 0.2
    assert point.z == -0.1


def test_extracts_hand_observation_and_normalized_pinch_distance() -> None:
    result = SimpleNamespace(hand_landmarks=[make_landmarks()])

    observation = extract_hand_observation(result)

    assert observation is not None
    assert observation.thumb_tip.x == 0.1
    assert observation.index_tip.x == 0.2
    assert observation.hand_scale == 0.5
    assert observation.normalized_pinch_distance == 0.2


def test_returns_none_when_no_hand_is_detected() -> None:
    assert extract_hand_observation(SimpleNamespace(hand_landmarks=[])) is None


def test_returns_none_for_incomplete_landmark_result() -> None:
    result = SimpleNamespace(hand_landmarks=[[SimpleNamespace(x=0.1, y=0.2, z=0.0)]])

    assert extract_hand_observation(result) is None


def test_returns_none_when_hand_scale_is_degenerate() -> None:
    landmarks = make_landmarks()
    landmarks[MIDDLE_FINGER_MCP] = SimpleNamespace(x=0.0, y=0.0, z=0.0)
    result = SimpleNamespace(hand_landmarks=[landmarks])

    assert extract_hand_observation(result) is None
    assert extract_index_fingertip(result) is not None



def test_detects_extended_five_finger_open_palm() -> None:
    landmarks = make_landmarks()
    positions = {
        WRIST: (0.0, 0.0),
        INDEX_FINGER_MCP: (0.1, 0.1),
        THUMB_IP: (-0.1, 0.1),
        THUMB_TIP: (-0.35, 0.2),
        6: (0.1, 0.3),
        8: (0.1, 0.6),
        MIDDLE_FINGER_MCP: (0.0, 0.5),
        10: (0.2, 0.3),
        12: (0.2, 0.7),
        14: (0.3, 0.3),
        16: (0.3, 0.6),
        18: (0.4, 0.2),
        20: (0.4, 0.5),
    }
    for index, (x, y) in positions.items():
        landmarks[index] = SimpleNamespace(x=x, y=y, z=0.0)

    observation = extract_hand_observation(SimpleNamespace(hand_landmarks=[landmarks]))

    assert observation is not None
    assert observation.is_open_palm is True


def test_does_not_detect_open_palm_when_a_finger_is_folded() -> None:
    landmarks = make_landmarks()
    positions = {
        WRIST: (0.0, 0.0),
        INDEX_FINGER_MCP: (0.1, 0.1),
        THUMB_IP: (-0.1, 0.1),
        THUMB_TIP: (-0.35, 0.2),
        6: (0.1, 0.3),
        8: (0.1, 0.6),
        MIDDLE_FINGER_MCP: (0.0, 0.5),
        10: (0.2, 0.3),
        12: (0.2, 0.7),
        14: (0.3, 0.3),
        16: (0.3, 0.6),
        18: (0.4, 0.2),
        20: (0.4, 0.5),
    }
    for index, (x, y) in positions.items():
        landmarks[index] = SimpleNamespace(x=x, y=y, z=0.0)
    landmarks[20] = SimpleNamespace(x=0.42, y=0.22, z=0.0)

    observation = extract_hand_observation(SimpleNamespace(hand_landmarks=[landmarks]))

    assert observation is not None
    assert observation.is_open_palm is False
