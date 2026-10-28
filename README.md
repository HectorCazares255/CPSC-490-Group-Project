# HoopVision: AI Basketball Shooting Analysis System

Repo for our CPSC-490 group project.

## Purpose

The purpose of this project is to implement AI in our idea, helping others improve their basketball skills without the need for a physical coach. Needless to say, our AI implementation may not be perfect, but by improving and revising, we hope it becomes usable enough to help others in the process.

[Project Status Report](https://docs.google.com/document/d/1py4CREjT-olf60v4HncS5TNhpuVKPUV9USRepxfTYDI/edit?usp=sharing)

## About

HoopVision takes a video of a basketball shot, tracks the player's body with pose
estimation (OpenCV + MediaPipe Pose), measures elbow angle and stance, and compares them
to research-backed target ranges to give form feedback.

Team: James Ubiadas, Aijahlin Jallo-Jamboria, Nghi Vu, Hector Cazares, Sergio Rodriguez

## Pipeline

```
video -> OpenCV preprocessing -> MediaPipe Pose landmarks -> joint angles
      -> shot selection -> feedback rules -> UI + session storage
```

## Setup

Requires Python 3.10 to 3.12 (MediaPipe does not support every newest Python release).
Dependency versions are pinned in `requirements.txt` on purpose, so everyone gets the same
MediaPipe Pose behavior. Do not upgrade them without telling the team.

```bash
git clone https://github.com/HectorCazares255/CPSC-490-Group-Project.git
cd CPSC-490-Group-Project
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/check_setup.py    # should print "Setup OK"
```

Every teammate should run `check_setup.py` and paste the output in the team chat before
moving on. If it fails, fix it before writing any code.

## Folder layout

| Folder | Purpose |
|---|---|
| `src/` | Application code (pose extraction, angles, shot selection, feedback, UI) |
| `tests/` | Automated tests |
| `scripts/` | One-off helper scripts (setup check, batch runs) |
| `data/raw/` | Original recorded videos (not committed, see `data/README.md`) |
| `data/processed/` | Landmark CSV/JSON output (not committed) |
| `data/validation/` | Small hand-measured angle sets used for testing (committed) |
| `docs/` | Proposal, status report, research notes, target angle ranges |

## Team workflow

1. Never commit directly to `main`. Create a branch: `git checkout -b yourname/short-task`.
2. Commit small and often with clear messages (`Add elbow angle calculation`).
3. Open a pull request and have one teammate review it before merging.
4. Update `PROGRESS.md` when a step changes status.

## Progress and schedule

See [`PROGRESS.md`](PROGRESS.md).
