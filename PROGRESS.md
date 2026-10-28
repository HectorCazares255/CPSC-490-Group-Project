# HoopVision Progress Tracker

Last updated: 2026-10-26

Status key: Done, In progress, Not started, Blocked, TBD (needs an owner)

## Phase schedule (from the Project Status Report)

| Phase | Start | End | Status |
|---|---|---|---|
| Research | 9/16/26 | 10/7/26 | Done |
| Development | 10/15/26 | 11/25/26 | In progress (started late, see below) |
| Testing | 11/26/26 | 12/7/26 | Not started |
| Buffer | 12/8/26 | 12/14/26 | Not started |

## Build steps

Target dates are proposed and should be confirmed by the team. The repo step was due
10/14 in the Plan/Goals table, so the schedule below compresses the rest to stay inside
the 11/25 end of Development.

| # | Step | Owner | Target | Status |
|---|---|---|---|---|
| 1 | Repo setup (README, requirements, structure, setup check) | James (with Hector) | 10/27 | In progress |
| 2 | Collect 10 to 15 sample shooting videos | TBD (everyone records) | 10/31 | Not started |
| 3 | Pose extraction: video to MediaPipe landmarks, skeleton overlay | TBD | 11/7 | Not started |
| 4 | Angle calculation: elbow angle and stance | TBD | 11/11 | Not started |
| 5 | Shot selection logic (pick the set/release frames, skip bad frames) | TBD | 11/14 | Not started |
| 6 | Feedback rules using research-backed target ranges | TBD (uses James's ranges) | 11/18 | Not started |
| 7 | Simple UI (upload video, show results) and session storage | TBD | 11/25 | Not started |
| 8 | Testing and validation (see James below) | James | 11/26 to 12/7 | Not started |
| 9 | Fixes, polish, presentation prep | Everyone | 12/8 to 12/14 | Not started |

## Per-person tracker

### James (Proposed Solution, Trial and Testing)

| Item | Target | Status |
|---|---|---|
| Create repo and setup guide | 10/27 | In progress |
| Target angle ranges document (`docs/target_angle_ranges.md`) from the biomechanics sources, including citation [4] | Was 10/15 | Confirm status |
| Validation set: hand-measure elbow angles on 10 to 20 frames (`data/validation/`) | 11/12 (after step 3 produces landmarks) | Not started |
| Script comparing MediaPipe angles to hand measurements | 11/14 | Not started |
| Coach or experienced-player review of system feedback on the same clips | 12/3 | Not started |

### Hector

| Item | Target | Status |
|---|---|---|
| Parts list and schedule from the proposal | n/a | Done |
| Needs a build-step assignment (suggest step 2 or 3) | 10/28 | TBD |

### Aijahlin, Nghi, Sergio

Each needs a build-step assignment. Suggested split: one on pose extraction and angle math
(steps 3 and 4), one on shot selection and feedback rules (steps 5 and 6), one on the UI
and session storage (step 7). Fill in names once the team agrees.

## Risks and open items

- Development started 10/15, but the repo is only being finished now, so the build is about
  11 days behind the plan. The compressed targets above absorb that.
- Step 3 (pose extraction) decides whether MediaPipe tracks the elbow reliably on our
  footage. If it does not, we find out early and adjust the camera angle or clothing.
- Several steps have no owner yet. Assign them at the next team meeting.

## Weekly log

| Week of | What got done | Blockers |
|---|---|---|
| 10/26 | Repo scaffolded | Waiting on team step assignments |
