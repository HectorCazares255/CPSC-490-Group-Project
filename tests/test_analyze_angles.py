"""Check CSV integration using synthetic landmarks in the extractor's format."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analyze_angles import analyze_csv


class TestAnalyzeAngles(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.source = Path(self.temp.name) / "landmarks.csv"
        self.output = Path(self.temp.name) / "angles.csv"

    def row(self, arm="right"):
        row = {"frame": "0", "time_s": "0.0000", "detected": "1"}
        for joint, point in zip(("shoulder", "elbow", "wrist"), ((0, 0), (0, 1), (1, 1))):
            for suffix, value in zip(("x", "y", "v"), (*point, 0.9)):
                row[f"{arm}_{joint}_{suffix}"] = value
        return row

    def write(self, rows):
        with self.source.open("w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    def test_both_arms(self):
        for arm in ("left", "right"):
            self.write([self.row(arm)])
            self.assertEqual(analyze_csv(self.source, self.output, arm), (1, 1))
            with self.output.open() as file:
                result = next(csv.DictReader(file))
            self.assertEqual(result["elbow_angle_deg"], "90.00")
            self.assertEqual(result["time_s"], "0.0000")
            self.assertEqual(result["arm"], arm)

    def test_unreliable_frames_remain_blank(self):
        rows = [self.row() for _ in range(5)]
        rows[0]["detected"] = "0"
        rows[1]["right_wrist_v"] = 0.1
        rows[2]["right_elbow_x"] = ""
        rows[3]["right_shoulder_v"] = "nan"
        for index, row in enumerate(rows):
            row["frame"] = str(index)
        self.write(rows)
        self.assertEqual(analyze_csv(self.source, self.output, "right"), (5, 1))
        with self.output.open() as file:
            results = list(csv.DictReader(file))
        self.assertEqual([r["status"] for r in results],
                         ["no_pose", "low_visibility", "invalid_coordinates", "invalid_visibility", "measured"])
        self.assertTrue(all(r["elbow_angle_deg"] == "" for r in results[:4]))
        self.assertEqual([r["frame"] for r in results], [str(i) for i in range(5)])

    def test_missing_columns_does_not_replace_output(self):
        self.source.write_text("frame,time_s,detected\n")
        self.output.write_text("keep this")
        with self.assertRaises(ValueError):
            analyze_csv(self.source, self.output, "right")
        self.assertEqual(self.output.read_text(), "keep this")

    def test_rejects_same_path_and_invalid_options(self):
        self.write([self.row()])
        original = self.source.read_bytes()
        with self.assertRaises(ValueError):
            analyze_csv(self.source, self.source, "right")
        self.assertEqual(self.source.read_bytes(), original)
        for threshold in (-0.1, 1.1, float("nan")):
            with self.assertRaises(ValueError):
                analyze_csv(self.source, self.output, "right", threshold)
        with self.assertRaises(ValueError):
            analyze_csv(self.source, self.output, "both")


if __name__ == "__main__":
    unittest.main()