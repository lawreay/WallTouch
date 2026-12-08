"""Tests for safe desktop pointer mapping and smoothing."""

import pytest

from walltouch.pointer_control import PointerController


class FakePointer:
    def __init__(self, size: tuple[int, int] = (1920, 1080)) -> None:
        self.size = size
        self.moves: list[tuple[int, int]] = []

    def screen_size(self) -> tuple[int, int]:
        return self.size

    def move_to(self, x: int, y: int) -> None:
        self.moves.append((x, y))


def test_pointer_is_disabled_until_explicitly_enabled() -> None:
    backend = FakePointer()
    controller = PointerController(backend)

    assert controller.update((400, 300), (800, 600)) is None
    assert backend.moves == []


def test_maps_projection_corners_to_desktop_corners() -> None:
    backend = FakePointer()
    controller = PointerController(backend, smoothing=1.0)
    controller.enable()

    assert controller.update((0, 0), (800, 600)) == (0, 0)
    assert controller.update((799, 599), (800, 600)) == (1919, 1079)
    assert backend.moves == [(0, 0), (1919, 1079)]


def test_clamps_points_outside_projection_to_desktop_bounds() -> None:
    backend = FakePointer()
    controller = PointerController(backend)
    controller.enable()

    assert controller.update((-50, 900), (800, 600)) == (0, 1079)


def test_smoothing_reduces_large_pointer_jumps() -> None:
    backend = FakePointer()
    controller = PointerController(backend, smoothing=0.5, dead_zone=0)
    controller.enable()

    controller.update((0, 0), (800, 600))
    result = controller.update((799, 599), (800, 600))

    assert result == (960, 540)
    assert backend.moves[-1] == (960, 540)


def test_tracking_loss_pauses_pointer_and_resumes_without_reactivation() -> None:
    backend = FakePointer()
    controller = PointerController(backend, smoothing=1.0)
    controller.enable()
    controller.update((100, 100), (800, 600))
    original_move_count = len(backend.moves)

    assert controller.update(None, (800, 600)) is None
    assert controller.enabled
    assert len(backend.moves) == original_move_count

    assert controller.update((200, 200), (800, 600)) == (480, 360)
    assert controller.enabled
    assert len(backend.moves) == original_move_count + 1


def test_disable_resets_smoothing_state() -> None:
    backend = FakePointer()
    controller = PointerController(backend)
    controller.enable()
    controller.update((100, 100), (800, 600))
    controller.disable()
    controller.enable()

    assert controller.update((700, 500), (800, 600)) == (1681, 901)


@pytest.mark.parametrize("smoothing", [0.0, -0.1, 1.1])
def test_rejects_invalid_smoothing(smoothing: float) -> None:
    with pytest.raises(ValueError, match="Smoothing"):
        PointerController(FakePointer(), smoothing=smoothing)


def test_rejects_negative_dead_zone() -> None:
    with pytest.raises(ValueError, match="Dead zone"):
        PointerController(FakePointer(), dead_zone=-1)


def test_backend_failure_disables_pointer() -> None:
    class FailingPointer(FakePointer):
        def move_to(self, x: int, y: int) -> None:
            raise OSError("simulated pointer failure")

    controller = PointerController(FailingPointer())
    controller.enable()

    with pytest.raises(OSError, match="simulated pointer failure"):
        controller.update((100, 100), (800, 600))

    assert not controller.enabled


def test_dead_zone_suppresses_sub_threshold_movement() -> None:
    backend = FakePointer()
    controller = PointerController(backend, smoothing=1.0, dead_zone=4.0)
    controller.enable()

    controller.update((100, 100), (800, 600))
    original_move_count = len(backend.moves)
    result = controller.update((101, 100), (800, 600))

    assert len(backend.moves) == original_move_count
    assert result == backend.moves[-1]


@pytest.mark.parametrize("dead_zone", [float("nan"), float("inf")])
def test_rejects_non_finite_dead_zone(dead_zone: float) -> None:
    with pytest.raises(ValueError, match="Dead zone"):
        PointerController(FakePointer(), dead_zone=dead_zone)


def test_three_sample_median_rejects_single_frame_landmark_spike() -> None:
    backend = FakePointer(size=(800, 600))
    controller = PointerController(backend, smoothing=1.0, dead_zone=0)
    controller.enable()

    controller.update((100, 100), (800, 600))
    controller.update((101, 100), (800, 600))
    result = controller.update((700, 500), (800, 600))

    assert result == (101, 100)
    assert backend.moves[-1] == (101, 100)


def test_suspended_pointer_holds_position_and_preserves_filter_history() -> None:
    backend = FakePointer(size=(800, 600))
    controller = PointerController(backend, smoothing=1.0, dead_zone=0)
    controller.enable()
    controller.update((100, 100), (800, 600))
    controller.update((101, 100), (800, 600))
    controller.update((102, 100), (800, 600))
    original_moves = list(backend.moves)

    assert controller.update((700, 500), (800, 600), suspended=True) == (101, 100)
    assert backend.moves == original_moves

    assert controller.update((103, 100), (800, 600)) == (102, 100)
    assert backend.moves[-1] == (102, 100)


def test_tracking_loss_clears_median_history() -> None:
    backend = FakePointer(size=(800, 600))
    controller = PointerController(backend, smoothing=1.0, dead_zone=0)
    controller.enable()
    controller.update((100, 100), (800, 600))
    controller.update(None, (800, 600))

    assert controller.update((700, 500), (800, 600)) == (700, 500)




def test_calibration_restore_preserves_pointer_and_click_arming() -> None:
    from walltouch.pointer_control import CalibrationInteractionRestore

    restore = CalibrationInteractionRestore()
    restore.capture(pointer_enabled=True, clicks_enabled=True)
    restore.calibration_completed()

    assert restore.pending
    assert restore.restore_if_ready(fingertip_available=False) is None
    assert restore.restore_if_ready(fingertip_available=True) is True
    assert not restore.pending


def test_calibration_restore_preserves_pointer_without_arming_clicks() -> None:
    from walltouch.pointer_control import CalibrationInteractionRestore

    restore = CalibrationInteractionRestore()
    restore.capture(pointer_enabled=True, clicks_enabled=False)
    restore.calibration_completed()

    assert restore.restore_if_ready(fingertip_available=True) is False


def test_calibration_does_not_enable_pointer_that_was_not_armed() -> None:
    from walltouch.pointer_control import CalibrationInteractionRestore

    restore = CalibrationInteractionRestore()
    restore.capture(pointer_enabled=False, clicks_enabled=False)
    restore.calibration_completed()

    assert restore.restore_if_ready(fingertip_available=True) is None
    assert not restore.pending


def test_restarting_calibration_does_not_overwrite_original_interaction_state() -> None:
    from walltouch.pointer_control import CalibrationInteractionRestore

    restore = CalibrationInteractionRestore()
    restore.capture(pointer_enabled=True, clicks_enabled=True)
    restore.capture(pointer_enabled=False, clicks_enabled=False)
    restore.calibration_completed()

    assert restore.restore_if_ready(fingertip_available=True) is True


def test_explicit_stop_cancels_pending_calibration_restore() -> None:
    from walltouch.pointer_control import CalibrationInteractionRestore

    restore = CalibrationInteractionRestore()
    restore.capture(pointer_enabled=True, clicks_enabled=True)
    restore.calibration_completed()
    restore.cancel()

    assert restore.restore_if_ready(fingertip_available=True) is None
    assert not restore.pending



def test_accuracy_completion_queues_activation_until_safe() -> None:
    from walltouch.pointer_control import AccuracyCheckInteractionActivation

    activation = AccuracyCheckInteractionActivation()
    activation.request()

    assert activation.pending
    assert not activation.activate_if_ready(False, True, True)
    assert not activation.activate_if_ready(True, False, True)
    assert not activation.activate_if_ready(True, True, False)
    assert activation.activate_if_ready(True, True, True)
    assert not activation.pending


def test_accuracy_activation_can_be_cancelled() -> None:
    from walltouch.pointer_control import AccuracyCheckInteractionActivation

    activation = AccuracyCheckInteractionActivation()
    activation.request()
    activation.cancel()

    assert not activation.activate_if_ready(True, True, True)
    assert not activation.pending
