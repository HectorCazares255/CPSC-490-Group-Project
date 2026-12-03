# HoopVision Progress Tracker

Last updated: 2026-12-02

Status key: Done, In progress, Not started, Blocked, TBD (needs an owner)

## Phase schedule (from the Project Status Report)

| Phase | Start | End | Status |
|---|---|---|---|
| Research | 9/16/26 | 10/7/26 | Done |
| Development | 10/15/26 | 11/25/26 | Demo working; the full product is next semester's class |
| Testing | 11/26/26 | 12/7/26 | In progress (2 clips hand-checked) |
| Buffer | 12/8/26 | 12/14/26 | Class presentation 12/9 |

## Team goals (from the Plan/Goals section)

| Goal | Owner | Due | Status |
|---|---|---|---|
| Start a GitHub repo for a proper coding environment | Hector | 10/14 | Done (scaffold added 10/28) |
| Define target angle ranges + trial/testing approach | James | 10/15 | In progress |
| Collect proper data for AI recognition (started dataset) | Everyone | 11/20 | Not started |
| Progress along coding: compiled code that runs and achieves its goal | Everyone | 11/20 | Not started |

## Build steps

Target dates are proposed and should be confirmed by the team. Owners come from the
Accountability Plan where it names one; "(proposed)" means we still need the person to agree.

| # | Step | Owner | Target | Status |
|---|---|---|---|---|
| 1 | Repo setup (README, requirements, structure, setup check) | Hector (repo), James (scaffold) | 10/28 | Done |
| 2 | Collect 10 to 15 sample shooting videos and quality-check them | Nghi (everyone records) | 10/31 | In progress (2 clips used so far; more would help) |
| 3 | Pose extraction: video to MediaPipe landmarks, skeleton overlay | Hector (proposed); James wrote the script | 11/7 | Done (person found in 210 of 210 and 60 of 60 frames on two clips) |
| 4 | Angle calculation: elbow angle and stance | Nghi, James | 11/11 | Done for the elbow angle (`src/angles.py`, `scripts/elbow_angle.py`); stance not started |
| 5 | Shot selection logic (pick the set/release frames, skip bad frames) | Nghi | 11/14 | In progress (clip trimming and preparation point selection in the app) |
| 6 | Feedback rules using James's target angle ranges | TBD | 11/18 | Partly (the demo compares the most bent elbow with the 50 to 69 degree range; no feedback rules yet) |
| 7 | App UI (upload video, show results) and session storage | Hector | 11/25 | SwiftUI iPhone app built (Xcode simulator); connecting it to the demo server is next |
| 8 | Testing and validation (see James below) | James | 11/26 to 12/7 | In progress (two hand-measurement passes done; the script reads 21 to 26 degrees too high) |
| 9 | Fixes, polish, presentation prep and documentation | Everyone (Sergio leads docs) | 12/8 to 12/14 | Not started |

## Per-person tracker

### James (Proposed Solution, Trial and Testing design)

| Item | Target | Status |
|---|---|---|
| Create repo scaffold and setup guide | 10/28 | Done |
| Target angle ranges document (`docs/target_angle_ranges.md`) from the biomechanics sources, including citation [4] | Was 10/15 | In progress |
| Validation set: hand-measure elbow angles on 10 to 20 frames (`data/validation/`) | 11/12 (after step 3 produces landmarks) | Done for 2 clips (8 frames each, measured twice on the first) |
| Script comparing MediaPipe angles to hand measurements (`scripts/compare_angles.py`) | 11/14 | Done |
| One-command demo (`scripts/demo.py`) and demo server (`scripts/serve.py`, `docs/server_api.md`) | 12/2 | Done, tested on James's computer |
| Draft Swift files for the app connection (`docs/swift_draft/`) | 12/2 | Draft, not yet built in Xcode |
| Coach or experienced-player review of system feedback on the same clips | 12/3 | Not started |

### Hector (code integration and environment)

| Item | Target | Status |
|---|---|---|
| GitHub repo | 10/14 | Done |
| Decide platform: iPhone app (SwiftUI) | 10/14 | Done |
| SwiftUI app (choose a video, review screen) | 12/2 | Done (Xcode simulator) |
| Connect the app to the demo server (see `docs/server_api.md`) | 12/5 | Not started |

### Nghi (video collection and quality checks)

| Item | Target | Status |
|---|---|---|
| Step 2: collect and quality-check sample videos | 10/31 | In progress |
| Elbow angle calculation with tests (`src/angles.py`, `src/analyze_angles.py`) | 12/2 | Done |
| Clip trimming and preparation point selection in the app | 12/2 | Done |
| Computing power for video analysis (see risks) | 10/20 | Open |

### Aijahlin (spiral development plan)

| Item | Target | Status |
|---|---|---|
| Spiral development diagram | 10/8 | Done |
| Privacy of video recordings (see risks) | 10/20 | Open |
| Needs a build-step assignment (suggest step 4 or 7) | 10/30 | TBD |

### Sergio (documentation and feedback writing)

| Item | Target | Status |
|---|---|---|
| Keep report and documentation updated | Ongoing | In progress |
| Camera quality and lighting (see risks) | 10/20 | Open |
| Needs a build-step assignment (suggest step 5 or 6 with James's ranges) | 10/30 | TBD |

## Risks and open items

| Risk | Owner | Proposed mitigation | Status |
|---|---|---|---|
| Hard to define "correct" shooting form | James | Use ranges from biomechanics research, validate with a coach | In progress |
| Poor camera quality or lighting hurts pose tracking | Sergio | Tripod, side view, good lighting (see `data/README.md`) | Open |
| Privacy of recorded videos | Aijahlin | Videos stay out of git, shared only in a private team Drive folder | Open |
| Computing power for long videos | Nghi | Keep clips short, downscale to 720p, process every Nth frame | Open |
| Platform decision | Hector | iPhone app in SwiftUI; the pose script runs in a local demo server the app calls | Decided |
| Elbow angle from MediaPipe reads about 21 to 26 degrees too high against hand measurements | James | The demo labels results as prototype estimates; next semester try a different pose model or hand tracking for the wrist | Open |
| Development started 10/15 but the repo finished 10/28, about 2 weeks behind | Everyone | Compressed step targets above | Open |

## Weekly log

| Week of | What got done | Blockers |
|---|---|---|
| 10/26 | Repo scaffolded, merged with Hector's README, pushed (10/28) | Waiting on build-step assignments and desktop vs mobile decision |
| 10/26 | Added a script to check video metadata and first-frame readability | Still needs testing with real shooting clips |
| 11/30 | Ran pose tracking on real clips, built elbow angle and validation scripts, hand-measured angles (script about 21 to 26 degrees too high) | Accuracy is too low for coaching feedback yet |
| 12/2 | One-command demo and demo server built and tested; Swift app files drafted; Nghi added angle code and clip trimming; Hector added the SwiftUI app | App is not connected to the pose script yet; presentation 12/9 |
