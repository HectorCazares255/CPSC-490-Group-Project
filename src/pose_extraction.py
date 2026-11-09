"""Step 3: turn a shooting video into a CSV of body landmarks.

Reads a video with OpenCV, runs MediaPipe Pose on every frame, and writes one CSV row per
frame. Optionally also writes a copy of the video with the skeleton drawn on it, so you can
check by eye that the tracking is correct before trusting any angle.

Usage (from the repo root, with the virtual environment active):

    python src/pose_extraction.py data/raw/hector_good_10ft_01.mp4
    python src/pose_extraction.py data/raw/clip.mp4 --overlay
    python src/pose_extraction.py data/raw/clip.mp4 --out data/processed --max-frames 60

Output CSV columns:
    frame        frame number, starting at 0
    time_s       time in seconds (frame / fps)
    detected     1 if MediaPipe found a person in this frame, 0 if not
    <name>_x     horizontal position in PIXELS (0 is the left edge)
    <name>_y     vertical position in PIXELS (0 is the top edge, y grows downward)
    <name>_z     MediaPipe's relative depth (not used for angles)
    <name>_v     visibility from 0 to 1 (how sure MediaPipe is the point is visible)
for each of the 33 landmarks, for example right_elbow_x, right_elbow_y, right_elbow_v.

x and y are in pixels on purpose. MediaPipe returns them as fractions of the image width and
height, and computing angles from those fractions distorts them when the video is not
square. Pixels keep angles correct.

Frames where no person is found have detected = 0 and empty landmark cells.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Iterator

import cv2
import mediapipe as mp

POSE = mp.solutions.pose
LANDMARK_NAMES = [lm.name.lower() for lm in POSE.PoseLandmark]


def csv_header() -> list[str]:
    header = ["frame", "time_s", "detected"]
    for name in LANDMARK_NAMES:
        header += [f"{name}_x", f"{name}_y", f"{name}_z", f"{name}_v"]
    return header


def extract_frames(
    video_path: Path,
    model_complexity: int = 1,
    max_frames: int | None = None,
    overlay_path: Path | None = None,
) -> Iterator[dict]:
    """Yield one dict per frame: {"frame", "time_s", "detected", "landmarks"}.

    "landmarks" is a list of 33 (x_px, y_px, z, visibility) tuples, or None when no person
    was detected. If overlay_path is given, a video with the skeleton drawn is written there.
    """
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    writer = None
    if overlay_path is not None:
        overlay_path.parent.mkdir(parents=True, exist_ok=True)
        writer = cv2.VideoWriter(
            str(overlay_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height)
        )

    drawing = mp.solutions.drawing_utils
    try:
        with POSE.Pose(
            static_image_mode=False,
            model_complexity=model_complexity,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        ) as pose:
            frame_idx = 0
            while True:
                if max_frames is not None and frame_idx >= max_frames:
                    break
                ok, frame = cap.read()
                if not ok:
                    break

                result = pose.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                if result.pose_landmarks:
                    landmarks = [
                        (lm.x * width, lm.y * height, lm.z, lm.visibility)
                        for lm in result.pose_landmarks.landmark
                    ]
                    if writer is not None:
                        drawing.draw_landmarks(
                            frame, result.pose_landmarks, POSE.POSE_CONNECTIONS
                        )
                else:
                    landmarks = None

                if writer is not None:
                    writer.write(frame)

                yield {
                    "frame": frame_idx,
                    "time_s": frame_idx / fps,
                    "detected": int(landmarks is not None),
                    "landmarks": landmarks,
                }
                frame_idx += 1
    finally:
        cap.release()
        if writer is not None:
            writer.release()


def extract_to_csv(
    video_path: Path,
    out_dir: Path,
    model_complexity: int = 1,
    max_frames: int | None = None,
    overlay: bool = False,
) -> tuple[Path, int, int]:
    """Run extraction and write the CSV. Returns (csv_path, frames_total, frames_detected)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"{video_path.stem}_landmarks.csv"
    overlay_path = out_dir / f"{video_path.stem}_overlay.mp4" if overlay else None

    total = 0
    detected = 0
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(csv_header())
        for row in extract_frames(video_path, model_complexity, max_frames, overlay_path):
            total += 1
            cells: list = [row["frame"], f"{row['time_s']:.4f}", row["detected"]]
            if row["landmarks"] is None:
                cells += [""] * (4 * len(LANDMARK_NAMES))
            else:
                detected += 1
                for x, y, z, v in row["landmarks"]:
                    cells += [f"{x:.2f}", f"{y:.2f}", f"{z:.5f}", f"{v:.4f}"]
            writer.writerow(cells)
    return csv_path, total, detected


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract MediaPipe Pose landmarks from a video.")
    parser.add_argument("video", type=Path, help="path to the video file")
    parser.add_argument("--out", type=Path, default=Path("data/processed"),
                        help="output folder (default: data/processed)")
    parser.add_argument("--overlay", action="store_true",
                        help="also save a video with the skeleton drawn on it")
    parser.add_argument("--model-complexity", type=int, choices=(0, 1, 2), default=1,
                        help="0 fastest, 2 most accurate (default: 1)")
    parser.add_argument("--max-frames", type=int, default=None,
                        help="stop after this many frames (useful for quick tests)")
    args = parser.parse_args()

    try:
        csv_path, total, detected = extract_to_csv(
            args.video, args.out, args.model_complexity, args.max_frames, args.overlay
        )
    except FileNotFoundError as exc:
        print(exc)
        return 1

    pct = 100 * detected / total if total else 0
    print(f"Wrote {csv_path}")
    print(f"Frames: {total}, person detected in {detected} ({pct:.0f}%)")
    if total and detected < 0.9 * total:
        print("Warning: the person was missed in many frames. Check lighting, framing, and "
              "that the whole body is in view. Re-run with --overlay to see what MediaPipe sees.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
