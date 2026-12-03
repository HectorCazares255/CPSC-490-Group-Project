"""Step 6: draw the script's arm points on your validation pictures, to see where it thinks
your shoulder, elbow and wrist are.

Reads data/processed/<clip>_landmarks.csv (from pose_extraction.py) and the pictures in
data/validation/frames/ (named frame_NNN.png). For each picture it crops around the arm,
zooms in, draws the three points and the angle, and writes data/validation/arm_check/.

Usage (from the repo root, with the virtual environment active):

    python scripts/draw_arm_points.py
    python scripts/draw_arm_points.py --side left
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from pathlib import Path

import cv2

JOINTS = ("shoulder", "elbow", "wrist")
COLORS = {"shoulder": (0, 165, 255), "elbow": (0, 255, 255), "wrist": (255, 128, 0)}  # BGR


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--landmarks", type=Path, default=Path("data/processed/p01_s01_01_landmarks.csv"))
    p.add_argument("--frames", type=Path, default=Path("data/validation/frames"))
    p.add_argument("--out", type=Path, default=Path("data/validation/arm_check"))
    p.add_argument("--side", choices=["right", "left"], default="right")
    p.add_argument("--zoom", type=float, default=2.0)
    a = p.parse_args()

    if not a.landmarks.is_file() or not a.frames.is_dir():
        print("Need the landmarks CSV and the frames folder. Check the paths.")
        return 1
    with open(a.landmarks, newline="") as f:
        rows = {int(r["frame"]): r for r in csv.DictReader(f)}

    a.out.mkdir(parents=True, exist_ok=True)
    done = 0
    for img_path in sorted(a.frames.glob("frame_*.png")):
        frame = int(re.search(r"(\d+)", img_path.stem).group(1))
        row = rows.get(frame)
        img = cv2.imread(str(img_path))
        if img is None or row is None or row.get(f"{a.side}_elbow_x", "") == "":
            print(f"frame {frame}: skipped (no picture or no pose)")
            continue
        pts = {j: (float(row[f"{a.side}_{j}_x"]), float(row[f"{a.side}_{j}_y"])) for j in JOINTS}
        vis = {j: float(row[f"{a.side}_{j}_v"]) for j in JOINTS}

        sh, el, wr = pts["shoulder"], pts["elbow"], pts["wrist"]
        v1, v2 = (sh[0] - el[0], sh[1] - el[1]), (wr[0] - el[0], wr[1] - el[1])
        ang = math.degrees(math.acos(max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))))))

        xs, ys = [q[0] for q in pts.values()], [q[1] for q in pts.values()]
        pad = 160
        x0, x1 = max(0, int(min(xs) - pad)), min(img.shape[1], int(max(xs) + pad))
        y0, y1 = max(0, int(min(ys) - pad)), min(img.shape[0], int(max(ys) + pad))
        crop = img[y0:y1, x0:x1].copy()
        z = a.zoom
        crop = cv2.resize(crop, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
        sc = {j: (int((q[0] - x0) * z), int((q[1] - y0) * z)) for j, q in pts.items()}
        cv2.line(crop, sc["shoulder"], sc["elbow"], (255, 255, 255), 2)
        cv2.line(crop, sc["elbow"], sc["wrist"], (255, 255, 255), 2)
        for j in JOINTS:
            cv2.circle(crop, sc[j], 9, (0, 0, 0), -1)
            cv2.circle(crop, sc[j], 7, COLORS[j], -1)
            cv2.putText(crop, f"{j} {vis[j]:.2f}", (sc[j][0] + 12, sc[j][1] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
            cv2.putText(crop, f"{j} {vis[j]:.2f}", (sc[j][0] + 12, sc[j][1] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        label = f"frame {frame}  script elbow angle {ang:.1f} deg"
        cv2.putText(crop, label, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 0, 0), 4)
        cv2.putText(crop, label, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)
        out = a.out / f"frame_{frame:03d}_check.png"
        cv2.imwrite(str(out), crop)
        print(f"frame {frame}: wrote {out}  (script angle {ang:.1f} deg)")
        done += 1
    print(f"Done: {done} pictures in {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
