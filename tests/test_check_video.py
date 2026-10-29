"""CLI tests using simulated OpenCV inputs; no real video decoding is tested."""

import importlib.util
import io
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


spec = importlib.util.spec_from_file_location(
    "check_video", Path(__file__).resolve().parents[1] / "scripts" / "check_video.py"
)
check_video = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_video)


def run_check(path, capture):
    cv2 = SimpleNamespace(
        VideoCapture=Mock(return_value=capture),
        CAP_PROP_FPS=1,
        CAP_PROP_FRAME_COUNT=2,
        error=RuntimeError,
    )
    output = io.StringIO()
    with patch.dict("sys.modules", {"cv2": cv2}), patch(
        "sys.argv", ["check_video.py", str(path)]
    ), redirect_stdout(output):
        result = check_video.main()
    return result, output.getvalue()


def test_missing_file(tmp_path):
    capture = Mock()
    result, output = run_check(tmp_path / "missing.mp4", capture)
    assert result == 1
    assert "File not found" in output
    capture.read.assert_not_called()


def test_metadata_report(tmp_path):
    path = tmp_path / "clip.mp4"
    path.touch()
    capture = Mock()
    capture.read.return_value = (True, SimpleNamespace(shape=(1080, 1920, 3), size=1))
    capture.get.side_effect = [29.97, 120]
    result, output = run_check(path, capture)
    assert result == 0
    assert "1920 x 1080 pixels" in output
    assert "4.00 seconds" in output
    assert "below" not in output
    assert "Watch the full clip" in output
    capture.release.assert_called_once()


def test_unknown_metadata(tmp_path):
    path = tmp_path / "clip.mp4"
    path.touch()
    capture = Mock()
    capture.read.return_value = (True, SimpleNamespace(shape=(720, 1280, 3), size=1))
    capture.get.side_effect = [float("nan"), 0]
    result, output = run_check(path, capture)
    assert result == 0
    assert "Frame rate: unknown" in output
    assert "Estimated duration: unknown" in output
    assert "below the 1080p" in output
    capture.release.assert_called_once()


def test_unreadable_frame(tmp_path):
    path = tmp_path / "clip.mp4"
    path.touch()
    capture = Mock()
    capture.read.return_value = (False, None)
    result, output = run_check(path, capture)
    assert result == 1
    assert "Could not read the first frame" in output
    capture.release.assert_called_once()