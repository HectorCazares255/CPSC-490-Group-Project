"""Tests for src/pose_extraction.py. They use a synthetic video, so no real footage is needed."""
import csv
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.pose_extraction import LANDMARK_NAMES, csv_header, extract_to_csv  # noqa: E402


def make_blank_video(path: Path, frames: int = 8, width: int = 160, height: int = 120) -> None:
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 30.0, (width, height))
    blank = np.zeros((height, width, 3), dtype=np.uint8)
    for _ in range(frames):
        writer.write(blank)
    writer.release()


def test_header_has_33_landmarks_with_four_columns_each():
    header = csv_header()
    assert len(LANDMARK_NAMES) == 33
    assert len(header) == 3 + 33 * 4
    assert "right_elbow_x" in header and "right_elbow_y" in header
    assert "left_shoulder_v" in header


def test_blank_video_gives_one_row_per_frame_and_no_detection(tmp_path):
    video = tmp_path / "blank.mp4"
    make_blank_video(video, frames=8)

    csv_path, total, detected = extract_to_csv(video, tmp_path / "out")

    assert total == 8
    assert detected == 0
    with open(csv_path) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 8
    assert [r["frame"] for r in rows] == [str(i) for i in range(8)]
    assert all(r["detected"] == "0" for r in rows)
    assert all(r["right_elbow_x"] == "" for r in rows)


def test_max_frames_limits_output(tmp_path):
    video = tmp_path / "blank.mp4"
    make_blank_video(video, frames=8)

    _, total, _ = extract_to_csv(video, tmp_path / "out", max_frames=3)

    assert total == 3


def test_overlay_video_is_written(tmp_path):
    video = tmp_path / "blank.mp4"
    make_blank_video(video, frames=4)

    extract_to_csv(video, tmp_path / "out", overlay=True)

    assert (tmp_path / "out" / "blank_overlay.mp4").stat().st_size > 0


def test_missing_video_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_to_csv(tmp_path / "nope.mp4", tmp_path / "out")
