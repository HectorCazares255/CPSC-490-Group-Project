"""HoopVision demo server: lets the phone app send a video and get the analysis back.

Run it on the computer that has the Python setup (from the repo root, venv active):

    pip install flask
    python scripts/serve.py              # then open http://127.0.0.1:8000/health
    python scripts/serve.py --port 9000

Endpoints (details and a Swift example are in docs/server_api.md):
    GET  /health                       -> {"status": "ok"}
    POST /analyze                      -> multipart form with a file field called "video"
                                          (optional form fields: side = auto|left|right)
                                          returns the summary as JSON
    GET  /results/<run_id>/<name>      -> annotated.mp4, plot.png or summary.json from that run

This is a LOCAL DEMO server: no login, no encryption. Run it only on your own computer or a
trusted network, never on the open internet.
"""
from __future__ import annotations

import argparse
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so "from src..." and "scripts" work
sys.path.insert(0, str(Path(__file__).resolve().parent))

from flask import Flask, jsonify, request, send_from_directory

import demo  # scripts/demo.py

RUNS_DIR = Path("data/server_runs")
MAX_SECONDS = 15  # longer clips are cut to this, to keep the wait short
OUTPUT_NAMES = {"annotated.mp4": "result_demo.mp4", "plot.png": "result_demo_plot.png", "summary.json": "result_summary.json"}
RUN_ID = re.compile(r"^[0-9a-f]{32}$")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024  # 200 MB upload limit
_busy = threading.Lock()  # one analysis at a time: pose tracking uses the whole CPU


def normalise(src: Path, dst: Path) -> Path:
    """Re-encode to a plain H.264 mp4 (also fixes phone rotation and HEVC), cut to MAX_SECONDS.

    Falls back to the original file if ffmpeg is not installed.
    """
    if not shutil.which("ffmpeg"):
        return src
    done = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-t", str(MAX_SECONDS),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(dst)],
        capture_output=True,
    )
    return dst if done.returncode == 0 and dst.is_file() else src


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/analyze")
def analyze():
    upload = request.files.get("video")
    if upload is None or not upload.filename:
        return jsonify(error='Send the video as a multipart form file field named "video".'), 400
    side = request.form.get("side", "auto")
    if side not in ("auto", "left", "right"):
        return jsonify(error='side must be "auto", "left" or "right".'), 400

    run_id = uuid.uuid4().hex
    run_dir = RUNS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    suffix = Path(upload.filename).suffix.lower()[:8] or ".mp4"
    raw = run_dir / f"upload{suffix}"
    upload.save(raw)

    started = time.time()
    with _busy:
        video = normalise(raw, run_dir / "input.mp4")
        try:
            summary = demo.analyze_video(video, run_dir, side=side, stem="result", log=lambda *_: None)
        except ValueError as err:
            return jsonify(error=str(err)), 422
        except Exception as err:  # unreadable or damaged video, etc.
            print(f"Analysis failed for run {run_id}: {err}", file=sys.stderr)  # details stay on the server
            return jsonify(error="Could not read this video. Try a different file (mp4 or mov)."), 422

    summary.pop("files", None)
    summary.pop("video", None)  # a server path means nothing to the phone
    summary.update(
        run_id=run_id,
        annotated_video_url=f"/results/{run_id}/annotated.mp4",
        plot_url=f"/results/{run_id}/plot.png",
        elapsed_s=round(time.time() - started, 1),
    )
    return jsonify(summary)


@app.get("/results/<run_id>/<name>")
def results(run_id: str, name: str):
    if not RUN_ID.match(run_id) or name not in OUTPUT_NAMES:
        return jsonify(error="Not found."), 404
    run_dir = (RUNS_DIR / run_id).resolve()
    if not (run_dir / OUTPUT_NAMES[name]).is_file():
        return jsonify(error="Not found."), 404
    return send_from_directory(run_dir, OUTPUT_NAMES[name], conditional=True)  # conditional = video seeking works


def lan_address() -> str:
    """This computer's address on the local network, for a phone on the same Wi-Fi."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))  # no data is sent; this just picks the right network card
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--host", default="0.0.0.0", help="0.0.0.0 lets a phone on the same Wi-Fi connect; use 127.0.0.1 for this computer only")
    p.add_argument("--port", type=int, default=8000)
    a = p.parse_args()
    print(f"HoopVision demo server (prototype, no login: trusted network only)")
    print(f"  This computer:  http://127.0.0.1:{a.port}/health")
    if a.host != "127.0.0.1":
        print(f"  Same Wi-Fi:     http://{lan_address()}:{a.port}/health")
    print("  Stop with Ctrl+C.")
    app.run(host=a.host, port=a.port, threaded=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
