"""Check a recording before adding it to the sample collection.

Run from the project folder:
    python scripts/check_video.py data/raw/p01_s01_01.mp4

This checks the first frame, not shooting form or the full clip.
"""

import argparse
import math
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path, help="Path to a recorded shooting clip")
    args = parser.parse_args()

    if not args.video.is_file():
        print(f"File not found: {args.video}")
        return 1

    try:
        import cv2
    except ImportError:
        print("OpenCV is missing. Run: pip install -r requirements.txt")
        return 1

    capture = cv2.VideoCapture(str(args.video))
    try:
        if not capture.isOpened():
            print("Could not open the video. Check the file and its format.")
            return 1

        success, frame = capture.read()
        if not success or frame is None or frame.size == 0:
            print("Could not read the first frame.")
            return 1

        height, width = frame.shape[:2]
        fps = capture.get(cv2.CAP_PROP_FPS)
        frames = capture.get(cv2.CAP_PROP_FRAME_COUNT)
        valid_fps = math.isfinite(fps) and fps > 0
        valid_frames = math.isfinite(frames) and frames > 0

        print(f"Video: {args.video.name}")
        print(f"Resolution: {width} x {height} pixels")
        print(f"Frame rate: {fps:.2f} fps" if valid_fps else "Frame rate: unknown")
        if valid_fps and valid_frames:
            duration = frames / fps
            print(f"Estimated duration: {duration:.2f} seconds")
            if duration < 3 or duration > 5:
                print("Note: aim for a 3 to 5 second clip containing the full shot.")
        else:
            print("Estimated duration: unknown")

        if min(width, height) < 1080 or max(width, height) < 1920:
            print("Note: resolution is below the 1080p recording target.")
        if valid_fps and fps < 29.5:
            print("Note: frame rate is below the approximately 30 fps target.")

        print("First frame decoded. Watch the full clip to check framing, lighting, and blur.")
        return 0
    except cv2.error as exc:
        print(f"Video check failed: {exc}")
        return 1
    finally:
        capture.release()


if __name__ == "__main__":
    raise SystemExit(main())