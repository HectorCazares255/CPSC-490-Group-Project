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

Requires Python 3.10, 3.11 or 3.12. MediaPipe does not support newer versions like 3.13.
Dependency versions are pinned in `requirements.txt` on purpose, so everyone gets the same
MediaPipe Pose behavior. Do not upgrade them without telling the team.

Pick the steps for your computer, run them in a terminal, and finish by running
`check_setup.py`. A few warning lines from MediaPipe while it runs are normal. Every teammate
should paste the output in the team chat before moving on. If it fails, fix it before
writing any code.

### Windows (PowerShell or Command Prompt)

Install Python 3.10 to 3.12 from python.org first, and check "Add python.exe to PATH" in the
installer. Then:

```
git clone https://github.com/HectorCazares255/CPSC-490-Group-Project.git
cd CPSC-490-Group-Project
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts\check_setup.py
```

If PowerShell says running scripts is disabled when you activate, run
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again, or use
Command Prompt instead.

### Mac

Install Python 3.10 to 3.12 if you don't have it (python.org or `brew install python@3.12`).
Then:

```bash
git clone https://github.com/HectorCazares255/CPSC-490-Group-Project.git
cd CPSC-490-Group-Project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/check_setup.py
```

### Windows with WSL (Ubuntu), or Ubuntu/Linux

Install a few packages once first. Without them you will likely see an `ensurepip` error when
creating the virtual environment, or a `libGL.so.1` error when running the check:

```bash
sudo apt update
sudo apt install -y python3.10-venv python3-pip libgl1
```

Then the same steps as Mac:

```bash
git clone https://github.com/HectorCazares255/CPSC-490-Group-Project.git
cd CPSC-490-Group-Project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/check_setup.py
```

Success looks like version lines for OpenCV, MediaPipe and NumPy, then `Setup OK`.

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
