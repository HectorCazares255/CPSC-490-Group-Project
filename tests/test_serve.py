"""Tests for scripts/serve.py. The slow video analysis is replaced by a stand-in."""
import importlib.util
import io
import sys
from pathlib import Path

import pytest

pytest.importorskip("flask")

scripts = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(scripts))
spec = importlib.util.spec_from_file_location("serve", scripts / "serve.py")
serve = importlib.util.module_from_spec(spec)
spec.loader.exec_module(serve)


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(serve, "RUNS_DIR", tmp_path)
    return serve.app.test_client()


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_analyze_without_a_file_is_a_400(client):
    r = client.post("/analyze")
    assert r.status_code == 400
    assert "video" in r.get_json()["error"]


def test_analyze_rejects_a_bad_side(client):
    r = client.post("/analyze", data={"video": (io.BytesIO(b"x"), "a.mp4"), "side": "up"})
    assert r.status_code == 400


def test_analyze_returns_the_summary(client, monkeypatch):
    def fake(video, out_dir, side="auto", stem=None, log=print, **_):
        (Path(out_dir) / f"{stem}_demo.mp4").write_bytes(b"video")
        return {"video": str(video), "side": "left", "frames": 3, "files": {}}

    monkeypatch.setattr(serve.demo, "analyze_video", fake)
    monkeypatch.setattr(serve, "normalise", lambda src, dst: src)
    r = client.post("/analyze", data={"video": (io.BytesIO(b"x"), "clip.mov")})
    body = r.get_json()
    assert r.status_code == 200
    assert body["side"] == "left"
    assert "video" not in body and "files" not in body  # server paths are not sent to the phone
    assert client.get(body["annotated_video_url"]).data == b"video"


def test_a_failed_analysis_is_a_422_with_a_message(client, monkeypatch):
    def fake(*a, **k):
        raise ValueError("No person found.")

    monkeypatch.setattr(serve.demo, "analyze_video", fake)
    monkeypatch.setattr(serve, "normalise", lambda src, dst: src)
    r = client.post("/analyze", data={"video": (io.BytesIO(b"x"), "clip.mp4")})
    assert r.status_code == 422
    assert r.get_json()["error"] == "No person found."


@pytest.mark.parametrize("path", ["/results/../etc/passwd", "/results/zzz/annotated.mp4",
                                  "/results/" + "a" * 32 + "/secret.txt", "/results/" + "a" * 32 + "/annotated.mp4"])
def test_results_refuses_bad_or_missing_paths(client, path):
    assert client.get(path).status_code == 404
