"""Unit tests for MediaPipe landmark result handling."""

from types import SimpleNamespace

from walltouch.tracking import INDEX_FINGER_TIP, extract_index_fingertip


def test_extracts_index_fingertip_from_first_hand() -> None:
    landmarks = [SimpleNamespace(x=0.0, y=0.0, z=0.0) for _ in range(21)]
    landmarks[INDEX_FINGER_TIP] = SimpleNamespace(x=0.25, y=0.75, z=-0.1)
    result = SimpleNamespace(hand_landmarks=[landmarks])

    point = extract_index_fingertip(result)

    assert point is not None
    assert point.x == 0.25
    assert point.y == 0.75
    assert point.z == -0.1


def test_returns_none_when_no_hand_is_detected() -> None:
    assert extract_index_fingertip(SimpleNamespace(hand_landmarks=[])) is None


def test_returns_none_for_incomplete_landmark_result() -> None:
    result = SimpleNamespace(hand_landmarks=[[SimpleNamespace(x=0.1, y=0.2, z=0.0)]])

    assert extract_index_fingertip(result) is None
