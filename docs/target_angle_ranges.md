# Target Angle Ranges for Shooting Form (Draft v0.1)

Owner: James Ubiadas | Last updated: 2026-11-03 | Status: draft, ranges not yet validated on our footage

## Purpose

HoopVision compares joint angles measured from a shooting video against target ranges and
gives feedback when a measurement falls outside its range (feedback rules, build step 6).
This document defines what we measure, the starting range for each measurement, where each
number comes from, and what we still have to confirm before the numbers go into code.

The starting ranges come from one lab study of proficient and non-proficient shooters [1].
They are starting points to be checked against our own recordings (see "Open decisions").

## Summary

| Measurement | When measured | How we compute it | Starting range (in range) | Source |
|---|---|---|---|---|
| Elbow angle | Preparatory phase (see open decision 1) | Interior angle at the elbow between the upper arm and forearm | 2-pt: 50 to 69 deg. 3-pt: 49 to 68 deg | [1] Table 1 and 2, PRO group |
| Release angle (secondary) | Ball release | Elevation of the shoulder-to-wrist line above horizontal | 2-pt: 46 to 62 deg. 3-pt: 46 to 59 deg | [1] Table 1 and 2, PRO group |
| Foot placement | Start of the shot | Shooting-side foot in front of, even with, or behind the other foot | No numeric range (see below) | [3] |

## 1. Elbow angle

- **Definition (as in [1]):** internal angle between the upper arm and the forearm. A smaller
  number means a more bent elbow.
- **What the study found:** proficient shooters (PRO) averaged 59.58 +/- 9.36 deg (2-point)
  and 58.43 +/- 9.41 deg (3-point). Non-proficient shooters (N-PRO) averaged 64.65 +/- 11.45
  and 66.24 +/- 10.81 deg. The PRO vs N-PRO difference was statistically significant [1].
- **Our starting range:** the PRO mean +/- 1 standard deviation, rounded: 50 to 69 deg
  (2-point) and 49 to 68 deg (3-point).
- **Timing matters:** [1] measured the elbow at the "initial concentric phase" (the
  preparatory phase; [2] describes it as the initial upward movement while the shooter is
  still on the ground), not at ball release. Neither paper gives a frame or timestamp. We
  have to define our own frame (open decision 1).
- **Elbow angle separates shooters, not individual shots:** in the made-vs-missed study [2],
  the elbow angle did not differ significantly between made and missed shots (2-point: median
  60 vs 61 deg, p = 0.601; 3-point: 60 vs 62 deg, p = 0.058). A shooter's elbow angle is a
  weak predictor of any one shot.
- **MediaPipe landmarks:** shoulder, elbow, wrist on the shooting side. Right-handed shooter:
  12, 14, 16. Left-handed: 11, 13, 15.

Angle at the elbow B from points A (shoulder), B (elbow), C (wrist):
`angle = degrees(arccos(dot(A - B, C - B) / (norm(A - B) * norm(C - B))))`

## 2. Release angle (secondary)

- **Definition (as in [1]):** angle between the fully extended upper limb and a line parallel
  to the ground, at ball release. This is not an elbow joint angle.
- **What the study found:** PRO 54.24 +/- 7.89 deg (2-point) and 52.81 +/- 6.34 deg (3-point);
  N-PRO 49.77 +/- 11.13 and 44.41 +/- 11.64 [1]. A separate made-vs-missed study reported
  the same pattern for 3-point shots: median 53 deg for made vs 48 deg for missed, p = 0.002 [2].
- **Our starting range:** PRO mean +/- 1 SD, rounded: 46 to 62 deg (2-point), 46 to 59 deg
  (3-point).
- **How we would measure it:** `degrees(atan2(shoulder_y - wrist_y, abs(wrist_x - shoulder_x)))`
  in image coordinates (y points down), using the shoulder and wrist landmarks at the release
  frame. The study does not say which landmarks defined the limb line, so this is our
  approximation.
- This is not in the MVP scope from the proposal (elbow angle and stance). Add it only if the
  elbow angle works well.

## 3. Stance and foot placement

We did not find a numeric stance range in the sources we checked.

- [1] reports ankle angle and heel height, but no stance width or foot positions.
- [3] compared three foot placements (shooting-side foot in front, even, or behind) in 11
  Division I women's players over 330 shots. Shooting percentages were 58.26%, 62.03% and
  71.43%, and the authors report no significant difference between them. Only 21 shots used
  the "behind" placement, and the paper gives no stance width or stagger distance.

So there is no research-backed "correct stance" to enforce. For the MVP we propose:
- Report the foot placement category per shot from a side view (ankle landmarks 27/28,
  heel 29/30, foot index 31/32), without calling any category wrong.
- Give feedback on consistency across a player's shots in a session, since consistency is
  the point of the session-storage feature.
- A side view cannot measure stance width. Width needs a front view, which we are not
  recording (see camera assumptions).

## Tolerance and feedback wording

Use the PRO standard deviation as the tolerance:

| Distance from the PRO mean | Label | Example feedback |
|---|---|---|
| Within 1 SD | In range | "Elbow angle: within the typical range." |
| 1 to 2 SD | Borderline | "Elbow angle: slightly outside the typical range." |
| More than 2 SD | Outside | "Elbow angle: outside the typical range, check your set position." |

Elbow, 2-point: borderline 41 to 78 deg. Elbow, 3-point: borderline 40 to 77 deg.
Release, 2-point: borderline 38 to 70 deg. Release, 3-point: borderline 40 to 65 deg.

**Why the wording stays soft:** the groups overlap heavily. The N-PRO elbow mean (64.65 deg)
sits inside the PRO range (50 to 69 deg). In [1], the 2-point model built from elbow angle,
elbow height and release angle classified 62.1% of shooters correctly, only modestly above
chance for two groups. Feedback should say "outside the typical range of proficient
shooters," not "incorrect form." The coach review in the Testing phase checks whether the
feedback matches an expert's read.

## Camera assumptions

- Side view of the shooting arm, camera on a tripod, same distance and height for every
  clip, 30 fps or better (the study video was 30 fps, side view [1]).
- Good lighting and fitted clothing, so the elbow and wrist are visible.
- MediaPipe accuracy depends on the camera's viewing angle and the movement being
  performed [4], so we keep the setup fixed and check tracking visually before trusting
  angles. This is also why the data guidelines in `data/README.md` specify the setup.

## Limitations

- [1] studied 29 recreational college-aged men (13 PRO, 16 N-PRO), right-hand dominant, in a
  lab with no defender and no technique instructions. Ranges may not transfer to other
  groups, such as women, youth, or experienced players.
- Proficiency was defined by shooting percentage (PRO: at least 50% on 2-point and 40% on
  3-point shots).
- Angles in [1] were digitized from 30 fps video in Kinovea. MediaPipe estimates landmarks
  automatically, so its numbers may differ.
- [2] appears to come from the same lab and participant group as [1] (both studied 29 males
  with matching average height, mass and age, using the same cameras and software), so treat
  it as supporting evidence, not independent confirmation.

## Open decisions (to settle during validation)

1. [ ] Define the preparatory-phase frame for the elbow measurement (for example, the first
   frame of upward movement after the lowest point of the dip). Check that hand-measured
   angles on our clips at that frame land near 59 +/- 9 deg. If they do not, our frame choice
   or camera view differs from the study.
2. [ ] Pick which arm and which landmarks to use for left- and right-handed shooters.
3. [ ] Decide whether release angle is in scope.
4. [ ] Decide the stance approach (foot-placement category and consistency only, or drop
   stance feedback from the MVP).
5. [ ] After the validation set (10 to 20 hand-measured frames), compare MediaPipe angles to
   hand measurements and update this document with our own numbers.

## Sources

[1] D. Cabarkapa, A. C. Fry, D. V. Cabarkapa, C. A. Myers, G. T. Jones, and M. A. Deane,
"Kinetic and kinematic characteristics of proficient and non-proficient 2-point and 3-point
basketball shooters," *Sports*, vol. 10, no. 1, p. 2, Dec. 2021, doi:
10.3390/sports10010002. (Reference [4] in the project proposal. The proposal omits the sixth
author, M. A. Deane.)

[2] "Differences in Biomechanical Characteristics between Made and Missed Jump Shots in Male
Basketball Players," *Biomechanics*, vol. 2, no. 3, pp. 352-360, 2022. (Add the authors from
the paper before citing.)

[3] C. Q. Williams, L. Webster, F. Spaniol, and R. Bonnette, "The effect of foot placement on
the jump shot accuracy of NCAA Division I basketball players," *The Sport Journal*. (Add the
year from the article page before citing.)

[4] S. Dill et al., "Accuracy evaluation of MediaPipe Pose for physical exercise analysis,"
*Curr. Dir. Biomed. Eng.*, vol. 9, no. 1, pp. 563-566, Sep. 2023, doi: 10.1515/cdbme-2023-1141.
(Reference [6] in the project proposal. Only the abstract was checked: accuracy depends on
camera viewing angle and exercise, and is high under optimal conditions. Check this title
against the paper itself, because an index page lists it as "Accuracy Evaluation of 3D Pose
Estimation with MediaPipe Pose for Physical Exercises.")
