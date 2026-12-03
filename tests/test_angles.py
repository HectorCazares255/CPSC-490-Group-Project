"""Known-coordinate tests; no video or MediaPipe installation is needed."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.angles import elbow_angle


class TestElbowAngle(unittest.TestCase):
    def test_right_angle(self):
        self.assertAlmostEqual(elbow_angle((0, 0), (0, 1), (1, 1)), 90)

    def test_straight_arm(self):
        self.assertAlmostEqual(elbow_angle((0, 0), (1, 0), (2, 0)), 180)

    def test_bent_arm(self):
        self.assertAlmostEqual(elbow_angle((1, 0), (0, 0), (1, 1)), 45)

    def test_zero_angle_is_valid(self):
        self.assertAlmostEqual(elbow_angle((1, 0), (0, 0), (2, 0)), 0)

    def test_mirrored_arm(self):
        right = elbow_angle((1, 0), (0, 0), (1, 1))
        left = elbow_angle((-1, 0), (0, 0), (-1, 1))
        self.assertAlmostEqual(right, left)

    def test_pixel_coordinates_and_csv_strings(self):
        self.assertAlmostEqual(
            elbow_angle(("200", "100"), ("100", "100"), ("200", "200")),
            45,
        )

    def test_overlapping_points(self):
        self.assertIsNone(elbow_angle((1, 1), (1, 1), (2, 2)))
        self.assertIsNone(elbow_angle((0, 0), (1, 1), (1, 1)))

    def test_invalid_points_in_any_position(self):
        for invalid in (None, (), (1,), (1, 2, 3), ("", ""),
                        (None, 1), ("bad", 1), (float("nan"), 1),
                        (1, float("inf"))):
            for position in range(3):
                points = [(0, 0), (0, 1), (1, 1)]
                points[position] = invalid
                with self.subTest(invalid=invalid, position=position):
                    self.assertIsNone(elbow_angle(*points))


if __name__ == "__main__":
    unittest.main()