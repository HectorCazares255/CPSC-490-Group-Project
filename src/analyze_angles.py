"""Add elbow angles to a landmark CSV without selecting a shot or judging form.

Usage: python -m src.analyze_angles data/processed/clip_landmarks.csv --arm right
"""

import argparse
import csv
import math
from pathlib import Path

from src.angles import elbow_angle


def analyze_csv(source, output, arm, min_visibility=0.5):
    """Write one result per input row, with blank angles for unreliable frames.

    Visibility is a configurable threshold, not an accuracy guarantee.
    Coordinates are pixels, matching src.pose_extraction's format.
    Returns (total_frames, measured_frames).
    """
    if arm not in ("left", "right"):
        raise ValueError("arm must be left or right")
    if not math.isfinite(min_visibility) or not 0 <= min_visibility <= 1:
        raise ValueError("min_visibility must be between 0 and 1")
    source, output = Path(source), Path(output)
    if source.resolve() == output.resolve():
        raise ValueError("Output must not overwrite the landmark CSV")
    joints = [f"{arm}_{joint}" for joint in ("shoulder", "elbow", "wrist")]
    required = {"frame", "time_s", "detected"}
    required.update(f"{joint}_{suffix}" for joint in joints for suffix in ("x", "y", "v"))
    total = measured = 0
    with source.open(newline="", encoding="utf-8-sig") as incoming:
        reader = csv.DictReader(incoming)
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("w", newline="", encoding="utf-8") as outgoing:
            writer = csv.writer(outgoing)
            writer.writerow(["frame", "time_s", "arm", "elbow_angle_deg", "status"])
            for row in reader:
                angle = None
                if row["detected"] != "1":
                    status = "no_pose"
                else:
                    try:
                        visibility = [float(row[f"{joint}_v"]) for joint in joints]
                    except (TypeError, ValueError):
                        visibility = []
                    if len(visibility) != 3 or any(
                        not math.isfinite(v) or not 0 <= v <= 1 for v in visibility
                    ):
                        status = "invalid_visibility"
                    elif min(visibility) < min_visibility:
                        status = "low_visibility"
                    else:
                        points = [(row[f"{joint}_x"], row[f"{joint}_y"]) for joint in joints]
                        angle = elbow_angle(*points)
                        status = "measured" if angle is not None else "invalid_coordinates"
                writer.writerow([row["frame"], row["time_s"], arm,
                                 "" if angle is None else f"{angle:.2f}", status])
                total += 1
                measured += angle is not None
    return total, measured


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--arm", required=True, choices=("left", "right"))
    parser.add_argument("--min-visibility", type=float, default=0.5)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    output = args.out or args.csv.with_name(f"{args.csv.stem}_{args.arm}_angles.csv")
    try:
        total, measured = analyze_csv(args.csv, output, args.arm, args.min_visibility)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Angle analysis failed: {exc}")
        return 1
    print(f"Wrote {output}: measured {measured} of {total} frames.")
    print("These are per-frame measurement, shot selection and form feedback are separate steps.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())