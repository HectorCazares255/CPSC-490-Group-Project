"""Tests for the pure helpers in scripts/demo.py (no video or MediaPipe needed)."""
import importlib.util
import math
from pathlib import Path

spec = importlib.util.spec_from_file_location("demo", Path(__file__).resolve().parent.parent / "scripts" / "demo.py")
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)


def test_right_angle():
    assert math.isclose(demo.angle_at((0, 1), (0, 0), (1, 0)), 90.0, abs_tol=1e-9)


def test_straight_arm_is_180():
    assert math.isclose(demo.angle_at((-1, 0), (0, 0), (1, 0)), 180.0, abs_tol=1e-9)


def test_zero_length_line_gives_none():
    assert demo.angle_at((0, 0), (0, 0), (1, 0)) is None


def test_smooth_removes_a_spike_and_keeps_gaps():
    out = demo.smooth([50, 50, 150, 50, None, 50], 3)
    assert out[2] == 50
    assert out[4] is None


def test_smooth_window_one_changes_nothing():
    assert demo.smooth([1, 5, 2], 1) == [1, 5, 2]
