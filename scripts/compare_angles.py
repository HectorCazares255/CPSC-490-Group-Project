"""Step 5: compare the script's elbow angles with your hand measurements.

Inputs
    data/processed/<clip>_elbow_angle.csv   written by scripts/elbow_angle.py
    data/validation/hand_angles.csv         your hand measurements: frame,hand_angle_deg
                                            (a frame may appear more than once; the
                                            measurements are averaged)

Usage (from the repo root, with the virtual environment active):

    python scripts/compare_angles.py
    python scripts/compare_angles.py --tolerance 5

Error is script minus hand, so a positive error means the script read a LARGER angle than you.
"""
from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def read_hand(path: Path) -> dict[int, list[float]]:
    hand: dict[int, list[float]] = defaultdict(list)
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            hand[int(row["frame"])].append(abs(float(row["hand_angle_deg"])))  # sign is only a direction
    return hand


def read_script(path: Path) -> dict[int, float | None]:
    out: dict[int, float | None] = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            out[int(row["frame"])] = float(row["angle_deg"]) if row["angle_deg"] != "" else None
    return out


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--script-csv", type=Path, default=Path("data/processed/p01_s01_01_elbow_angle.csv"))
    p.add_argument("--hand", type=Path, default=Path("data/validation/hand_angles.csv"))
    p.add_argument("--tolerance", type=float, default=5.0, help="degrees counted as 'close enough'")
    p.add_argument("--out", type=Path, default=Path("data/validation"))
    a = p.parse_args()

    for path in (a.script_csv, a.hand):
        if not path.is_file():
            print(f"File not found: {path}")
            return 1
    hand, script = read_hand(a.hand), read_script(a.script_csv)

    rows, skipped = [], []
    for frame in sorted(hand):
        h = statistics.mean(hand[frame])
        s = script.get(frame)
        if s is None:
            skipped.append(frame)
            continue
        rows.append({"frame": frame, "hand": h, "n_hand": len(hand[frame]), "script": s, "error": s - h})

    if not rows:
        print("No frames could be compared.")
        return 1

    print(f"{'frame':>5} {'hand':>7} {'script':>7} {'error':>7}   within {a.tolerance:g}°?")
    for r in rows:
        ok = "yes" if abs(r["error"]) <= a.tolerance else "NO"
        note = f"  (hand avg of {r['n_hand']})" if r["n_hand"] > 1 else ""
        print(f"{r['frame']:>5} {r['hand']:>7.1f} {r['script']:>7.1f} {r['error']:>+7.1f}   {ok}{note}")
    if skipped:
        print(f"Skipped (script had no usable angle for these frames): {skipped}")

    errs = [r["error"] for r in rows]
    absd = [abs(e) for e in errs]
    close = sum(1 for e in absd if e <= a.tolerance)
    print()
    print(f"Frames compared:            {len(rows)}")
    print(f"Mean absolute error:        {statistics.mean(absd):.1f} deg")
    print(f"Median absolute error:      {statistics.median(absd):.1f} deg")
    print(f"Largest error:              {max(absd):.1f} deg (frame {rows[absd.index(max(absd))]['frame']})")
    print(f"Average bias (script-hand): {statistics.mean(errs):+.1f} deg")
    print(f"Within {a.tolerance:g} deg:               {close} of {len(rows)} ({100 * close / len(rows):.0f}%)")

    a.out.mkdir(parents=True, exist_ok=True)
    out_csv = a.out / "comparison.csv"
    with open(out_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["frame", "hand_angle_deg", "script_angle_deg", "error_deg"])
        for r in rows:
            w.writerow([r["frame"], f"{r['hand']:.1f}", f"{r['script']:.1f}", f"{r['error']:+.1f}"])
    print(f"Wrote {out_csv}")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return 0
    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    lim = [0, 190]
    ax.plot(lim, lim, color="gray", lw=1, label="perfect agreement")
    ax.fill_between(lim, [x - a.tolerance for x in lim], [x + a.tolerance for x in lim], color="gray", alpha=0.15, label=f"±{a.tolerance:g}°")
    ax.scatter([r["hand"] for r in rows], [r["script"] for r in rows], color="#ED7D31", zorder=3)
    for r in rows:
        ax.annotate(str(r["frame"]), (r["hand"], r["script"]), textcoords="offset points", xytext=(5, 4), fontsize=8)
    ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
    ax.set_xlabel("hand-measured elbow angle (degrees)"); ax.set_ylabel("script elbow angle (degrees)")
    ax.set_title("Script vs hand measurement"); ax.legend(loc="upper left", fontsize=8); ax.grid(alpha=0.3)
    fig.tight_layout()
    out_png = a.out / "comparison.png"
    fig.savefig(out_png, dpi=150)
    print(f"Wrote {out_png}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
