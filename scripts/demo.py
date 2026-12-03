"""HoopVision demo: one command from a shooting video to an annotated video and a summary.

What it does
    1. Finds 33 body points in every frame (the same code as src/pose_extraction.py).
    2. Measures the elbow angle of the shooting arm in every frame and smooths it a little.
    3. Writes an annotated video (skeleton, arm, live elbow angle), an angle plot, and a small
       JSON file with the numbers, which a phone app could read later.

Usage (from the repo root, with the virtual environment active):

    python scripts/demo.py data/raw/p02_s01_01.mp4
    python scripts/demo.py data/raw/p01_s01_01.mp4 --side right
    python scripts/demo.py data/raw/clip.mp4 --smooth 7 --out data/demo

Important: this is a prototype. In our hand checks the elbow angle was 21 to 24 degrees too
high on average, so the numbers are estimates and the output says so.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so "from src..." works

REFERENCE_RANGE = (50, 69)  # early-shot elbow angle, proficient 2-point shooters (docs/target_angle_ranges.md)
MIN_VISIBILITY = 0.5
CAVEAT = "Prototype estimate: can be 20+ degrees off"


# ---- pure helpers (these are tested in tests/test_demo.py) -------------------------------

def angle_at(a, b, c):
    """Angle in degrees at point b between the lines b->a and b->c. None if a line has no length."""
    ax, ay, bx, by = a[0] - b[0], a[1] - b[1], c[0] - b[0], c[1] - b[1]
    length = math.hypot(ax, ay) * math.hypot(bx, by)
    if length == 0:
        return None
    cosine = (ax * bx + ay * by) / length
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


def smooth(values, window):
    """Median of each value and its neighbours. Missing values (None) stay missing."""
    if window <= 1:
        return list(values)
    half = window // 2
    out = []
    for i, v in enumerate(values):
        if v is None:
            out.append(None)
            continue
        near = [x for x in values[max(0, i - half): i + half + 1] if x is not None]
        out.append(statistics.median(near))
    return out


def pick_side(frames, names):
    """The arm MediaPipe sees best: the side with the higher mean visibility."""
    best, best_vis = "right", -1.0
    for side in ("right", "left"):
        idx = [names.index(f"{side}_{j}") for j in ("shoulder", "elbow", "wrist")]
        vals = [f["landmarks"][i][3] for f in frames if f["landmarks"] for i in idx]
        mean = sum(vals) / len(vals) if vals else 0.0
        if mean > best_vis:
            best, best_vis = side, mean
    return best


def elbow_angles(frames, names, side):
    """One angle per frame, or None where there is no pose or any of the three points is unsure."""
    idx = [names.index(f"{side}_{j}") for j in ("shoulder", "elbow", "wrist")]
    angles = []
    for f in frames:
        lm = f["landmarks"]
        if lm is None or min(lm[i][3] for i in idx) < MIN_VISIBILITY:
            angles.append(None)
        else:
            angles.append(angle_at(lm[idx[0]], lm[idx[1]], lm[idx[2]]))
    return angles


# ---- drawing and output -------------------------------------------------------------------

def write_annotated_video(video, frames, names, side, angles, out_path):
    import cv2
    import mediapipe as mp

    connections = list(mp.solutions.pose.POSE_CONNECTIONS)
    idx = [names.index(f"{side}_{j}") for j in ("shoulder", "elbow", "wrist")]
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    s = min(h, w) / 1080.0  # scale lines and text to the video size (shorter side, so portrait fits too)
    raw = out_path.with_suffix(".raw.mp4")
    writer = cv2.VideoWriter(str(raw), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    for f, ang in zip(frames, angles):
        ok, img = cap.read()
        if not ok:
            break
        lm = f["landmarks"]
        if lm:
            for a, b in connections:
                if lm[a][3] > 0.3 and lm[b][3] > 0.3:
                    cv2.line(img, (int(lm[a][0]), int(lm[a][1])), (int(lm[b][0]), int(lm[b][1])),
                             (255, 255, 255), max(1, int(2 * s)))
            pts = [(int(lm[i][0]), int(lm[i][1])) for i in idx]
            cv2.line(img, pts[0], pts[1], (49, 125, 237), max(2, int(5 * s)))  # orange (BGR)
            cv2.line(img, pts[1], pts[2], (49, 125, 237), max(2, int(5 * s)))
            for p, col in zip(pts, [(0, 165, 255), (0, 255, 255), (255, 128, 0)]):
                cv2.circle(img, p, max(4, int(9 * s)), (0, 0, 0), -1)
                cv2.circle(img, p, max(3, int(7 * s)), col, -1)
        text = f"Elbow angle: {ang:.0f} deg" if ang is not None else "Elbow angle: --"
        cv2.rectangle(img, (0, 0), (int(560 * s), int(70 * s)), (0, 0, 0), -1)
        cv2.putText(img, text, (int(14 * s), int(48 * s)), cv2.FONT_HERSHEY_SIMPLEX, 1.2 * s, (255, 255, 255), max(2, int(3 * s)))
        cv2.rectangle(img, (0, h - int(52 * s)), (int(760 * s), h), (0, 0, 0), -1)
        cv2.putText(img, CAVEAT, (int(14 * s), h - int(16 * s)), cv2.FONT_HERSHEY_SIMPLEX, 0.9 * s, (200, 200, 255), max(1, int(2 * s)))
        writer.write(img)
    cap.release()
    writer.release()
    if shutil.which("ffmpeg"):  # re-encode so it plays everywhere (browsers, PowerPoint, slides)
        done = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-c:v", "libx264",
                               "-pix_fmt", "yuv420p", str(out_path)])
        if done.returncode == 0:
            raw.unlink()
            return out_path
    raw.replace(out_path)
    return out_path


def write_plot(times, angles, side, out_path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.axhspan(*REFERENCE_RANGE, color="#ED7D31", alpha=0.18, label=f"typical early-shot range {REFERENCE_RANGE[0]}-{REFERENCE_RANGE[1]} deg")
    ax.plot([t for t, a in zip(times, angles) if a is not None], [a for a in angles if a is not None], lw=2, color="#002D56")
    ax.set_xlabel("time (s)")
    ax.set_ylabel(f"{side} elbow angle (deg)")
    ax.set_title("Elbow angle over the shot (prototype estimate)")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    return out_path


def analyze_video(video, out_dir, side="auto", smooth_window=5, model_complexity=1, stem=None, log=print):
    """Run the whole analysis on one video and write the outputs. Returns the summary dict.

    The dict has the numbers plus "files": {"video", "plot", "json"} (paths as text; plot may be None).
    Raises ValueError with a plain-English message if no person or no usable angle is found.
    """
    from src.pose_extraction import LANDMARK_NAMES, extract_frames

    video, out_dir = Path(video), Path(out_dir)
    stem = stem or video.stem
    log("1/3 Finding body points in every frame...")
    frames = list(extract_frames(video, model_complexity=model_complexity))
    detected = sum(1 for f in frames if f["landmarks"])
    log(f"    Person detected in {detected} of {len(frames)} frames")
    if not detected:
        raise ValueError("No person found. Try a clip where the whole body is visible.")

    chosen = pick_side(frames, LANDMARK_NAMES) if side == "auto" else side
    log(f"2/3 Measuring the {chosen} elbow angle" + (" (picked automatically)" if side == "auto" else ""))
    angles = smooth(elbow_angles(frames, LANDMARK_NAMES, chosen), smooth_window)
    valid = [(i, v) for i, v in enumerate(angles) if v is not None]
    if not valid:
        raise ValueError("No usable elbow angle. Try the other arm (side).")
    times = [f["time_s"] for f in frames]
    low, high = min(valid, key=lambda t: t[1]), max(valid, key=lambda t: t[1])

    out_dir.mkdir(parents=True, exist_ok=True)
    log("3/3 Writing the annotated video, plot and summary...")
    video_out = write_annotated_video(video, frames, LANDMARK_NAMES, chosen, angles, out_dir / f"{stem}_demo.mp4")
    plot_out = write_plot(times, angles, chosen, out_dir / f"{stem}_demo_plot.png")
    json_out = out_dir / f"{stem}_summary.json"
    summary = {
        "video": str(video), "side": chosen, "frames": len(frames), "frames_with_person": detected,
        "frames_with_angle": len(valid), "fps_time_s": times[1] if len(times) > 1 else None,
        "most_bent": {"frame": low[0], "time_s": round(times[low[0]], 3), "angle_deg": round(low[1], 1)},
        "most_straight": {"frame": high[0], "time_s": round(times[high[0]], 3), "angle_deg": round(high[1], 1)},
        "reference_range_deg": list(REFERENCE_RANGE),
        "note": CAVEAT + " (21-24 degrees too high on average in our hand checks)",
        "angle_deg_per_frame": [None if v is None else round(v, 1) for v in angles],
    }
    json_out.write_text(json.dumps(summary, indent=2))
    summary["files"] = {"video": str(video_out), "plot": str(plot_out) if plot_out else None, "json": str(json_out)}
    return summary


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video", type=Path)
    p.add_argument("--side", choices=["auto", "right", "left"], default="auto", help="shooting arm (auto picks the best-seen arm)")
    p.add_argument("--smooth", type=int, default=5, help="median window in frames (1 turns smoothing off)")
    p.add_argument("--model-complexity", type=int, choices=[0, 1, 2], default=1)
    p.add_argument("--out", type=Path, default=Path("data/demo"))
    a = p.parse_args()

    if not a.video.is_file():
        print(f"File not found: {a.video}")
        return 1
    try:
        s = analyze_video(a.video, a.out, a.side, a.smooth, a.model_complexity)
    except ValueError as err:
        print(err)
        return 1

    print()
    print(f"Most bent elbow:     {s['most_bent']['angle_deg']:.0f} deg at {s['most_bent']['time_s']:.2f} s (typical early-shot range {REFERENCE_RANGE[0]}-{REFERENCE_RANGE[1]} deg)")
    print(f"Most straight elbow: {s['most_straight']['angle_deg']:.0f} deg at {s['most_straight']['time_s']:.2f} s")
    print(f"NOTE: {CAVEAT}.")
    print(f"Annotated video: {s['files']['video']}")
    if s["files"]["plot"]:
        print(f"Plot:            {s['files']['plot']}")
    print(f"Summary data:    {s['files']['json']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
