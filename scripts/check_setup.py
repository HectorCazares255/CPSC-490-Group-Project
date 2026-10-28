"""Confirm the HoopVision dependencies import and MediaPipe Pose can be created."""
import sys


def main() -> int:
    print(f"Python {sys.version.split()[0]}")
    try:
        import cv2
        import mediapipe as mp
        import numpy as np
    except ImportError as exc:
        print(f"Missing dependency: {exc}")
        print("Run: pip install -r requirements.txt")
        return 1

    print(f"OpenCV {cv2.__version__}")
    print(f"MediaPipe {mp.__version__}")
    print(f"NumPy {np.__version__}")

    try:
        with mp.solutions.pose.Pose(static_image_mode=True) as pose:
            blank = np.zeros((256, 256, 3), dtype=np.uint8)
            pose.process(cv2.cvtColor(blank, cv2.COLOR_BGR2RGB))
    except Exception as exc:  # noqa: BLE001
        print(f"MediaPipe Pose failed to start: {exc}")
        return 1

    print("Setup OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
