"""Step 4: compute the elbow angle of the shooting arm for every frame.

Reads the landmarks CSV written by src/pose_extraction.py and, for each frame, measures the
angle at the elbow between the upper arm (elbow to shoulder) and the forearm (elbow to wrist).
180 degrees is a straight arm; smaller means more bent.

Usage (from the repo root, with the virtual environment active):

    python scripts/elbow_angle.py data/processed/p01_s01_01_landmarks.csv
    python scripts/elbow_angle.py data/processed/p01_s01_01_landmarks.csv --side left

Writes <video>_elbow_angle.csv (and <video>_elbow_angle.png if matplotlib is installed).
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path

JOINTS = ("shoulder", "elbow", "wrist")


def read_rows(csv_path: Path) -> list[dict]:
    with open(csv_path, newline="") as f:
        return list(csv.DictReader(f))


def number(row: dict, column: str) -> float | None:
    """Return a cell as a float, or None if the cell is empty or missing."""
    text = row.get(column, "")
    return float(text) if text not in ("", None) else None


def point(row: dict, side: str, joint: str):
    """Return (x, y, visibility) for one landmark, or None if this frame has no pose."""
    name = f"{side}_{joint}"
    x, y, v = number(row, f"{name}_x"), number(row, f"{name}_y"), number(row, f"{name}_v")
    if x is None or y is None or v is None:
        return None
    return x, y, v


def angle_at(a, b, c) -> float | None:
    """Angle in degrees at point b, between the lines b->a and b->c."""
    ax, ay = a[0] - b[0], a[1] - b[1]
    bx, by = c[0] - b[0], c[1] - b[1]
    length = math.hypot(ax, ay) * math.hypot(bx, by)
    if length == 0:
        return None
    cosine = (ax * bx + ay * by) / length
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))  # clamp: rounding can pass 1


def mean_visibility(rows: list[dict], side: str) -> float:
    values = []
    for row in rows:
        for joint in JOINTS:
            p = point(row, side, joint)
            if p is not None:
                values.append(p[2])
    return sum(values) / len(values) if values else 0.0


def compute(rows: list[dict], side: str, min_vis: float) -> list[dict]:
    results = []
    for row in rows:
        pts = [point(row, side, j) for j in JOINTS]
        angle, worst = None, None
        if all(p is not None for p in pts):
            worst = min(p[2] for p in pts)
            if worst >= min_vis:
                angle = angle_at(pts[0], pts[1], pts[2])
        results.append({"frame": int(row["frame"]), "time_s": float(row["time_s"]),
                        "angle_deg": angle, "min_visibility": worst})
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("landmarks_csv", type=Path)
    parser.add_argument("--side", choices=["auto", "right", "left"], default="auto",
                        help="shooting arm (auto picks the arm MediaPipe sees best)")
    parser.add_argument("--min-vis", type=float, default=0.5,
                        help="ignore frames where any of the 3 points is below this visibility")
    parser.add_argument("--out", type=Path, default=Path("data/processed"))
    args = parser.parse_args()

    if not args.landmarks_csv.is_file():
        print(f"File not found: {args.landmarks_csv}")
        return 1
    rows = read_rows(args.landmarks_csv)
    if not rows:
        print("The CSV has no rows.")
        return 1

    vis = {s: mean_visibility(rows, s) for s in ("right", "left")}
    side = max(vis, key=vis.get) if args.side == "auto" else args.side
    print(f"Mean visibility  right arm: {vis['right']:.2f}   left arm: {vis['left']:.2f}")
    print(f"Using the {side} arm" + (" (picked automatically)" if args.side == "auto" else ""))

    results = compute(rows, side, args.min_vis)
    valid = [r for r in results if r["angle_deg"] is not None]
    print(f"Frames with a usable angle: {len(valid)} of {len(results)}")
    if not valid:
        print("No usable frames. Try --min-vis 0.3 or the other --side.")
        return 1

    lowest = min(valid, key=lambda r: r["angle_deg"])
    highest = max(valid, key=lambda r: r["angle_deg"])
    print(f"Most bent:     {lowest['angle_deg']:.1f} deg at frame {lowest['frame']} ({lowest['time_s']:.2f} s)")
    print(f"Most straight: {highest['angle_deg']:.1f} deg at frame {highest['frame']} ({highest['time_s']:.2f} s)")

    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.landmarks_csv.stem.removesuffix("_landmarks")
    out_csv = args.out / f"{stem}_elbow_angle.csv"
    with open(out_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["frame", "time_s", "angle_deg", "min_visibility"])
        for r in results:
            writer.writerow([r["frame"], f"{r['time_s']:.4f}",
                             "" if r["angle_deg"] is None else f"{r['angle_deg']:.1f}",
                             "" if r["min_visibility"] is None else f"{r['min_visibility']:.3f}"])
    print(f"Wrote {out_csv}")

    try:
        import matplotlib
        matplotlib.use("Agg")  # draw to a file; no window needed in WSL
        import matplotlib.pyplot as plt
    except ImportError:
        print("No plot made. For one, run: pip install matplotlib")
        return 0
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot([r["time_s"] for r in valid], [r["angle_deg"] for r in valid], marker=".", lw=1)
    ax.set_xlabel("time (s)")
    ax.set_ylabel(f"{side} elbow angle (degrees)")
    ax.set_title(f"Elbow angle over time: {stem}")
    ax.grid(alpha=0.3)
    out_png = args.out / f"{stem}_elbow_angle.png"
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    print(f"Wrote {out_png}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
