# Target Angle Ranges

James Ubiadas, draft, Nov 3, 2026

## What this is for

HoopVision measures a couple of joint angles from a shooting video and compares them to the
range we'd expect from a good shooter. This doc explains which angles we measure, what range
we start with for each one, and where the numbers come from.

These ranges are a starting point. We still have to test them on our own videos before we
trust them.

## The ranges at a glance

| Angle | 2-point shots | 3-point shots | Source |
|---|---|---|---|
| Elbow angle (early in the shot, while the elbow is bent) | 50 to 69° | 49 to 68° | [1] |
| Release angle (how high the arm points when the ball leaves the hand) | 46 to 62° | 46 to 59° | [1] |
| Foot placement | no range | no range | [3] |

## Where the numbers come from

Our main source [1] filmed 29 men shooting in a lab and compared two groups. The "proficient"
group (13 people) made at least 50% of their 2-pointers and 40% of their 3-pointers. The
other group (16 people) did not.

| | Proficient | Not proficient |
|---|---|---|
| Elbow angle, 2-point | 59.58° ± 9.36 | 64.65° ± 11.45 |
| Elbow angle, 3-point | 58.43° ± 9.41 | 66.24° ± 10.81 |
| Release angle, 2-point | 54.24° ± 7.89 | 49.77° ± 11.13 |
| Release angle, 3-point | 52.81° ± 6.34 | 44.41° ± 11.64 |

The number after the ± is the standard deviation, which is how much the angle varies from
person to person. We took the proficient group's average, plus and minus one standard
deviation, as the "in range" band. For example, 59.58 ± 9.36 gives roughly 50 to 69°.

## 1. Elbow angle

This is the angle inside the elbow, between the upper arm and the forearm. A smaller number
means a more bent elbow.

The study measured it early in the shot, during the "preparatory phase" (the first upward
movement while the shooter is still on the ground). It was not measured at release. Neither
paper says exactly which frame they used, so we have to pick our own (see the to-do list).

In the made-versus-missed study [2], elbow angle did not differ much between made and missed
shots (2-point: 60° vs 61°, p = 0.601; 3-point: 60° vs 62°, p = 0.058). So it helps tell
better shooters from worse ones overall, but it can't predict a single shot.

How we measure it with MediaPipe: use the shoulder, elbow and wrist on the shooting arm
(landmarks 12, 14, 16 for a right-handed shooter, 11, 13, 15 for a left-handed one). With the
shoulder as A, elbow as B and wrist as C:

`angle = degrees(arccos(dot(A - B, C - B) / (norm(A - B) * norm(C - B))))`

## 2. Release angle (optional)

This is how far above horizontal the arm points when the ball is released. It is not an elbow
angle. The study defined it as the angle between the fully extended arm and a line parallel
to the ground.

The made-versus-missed study [2] found this one does matter for 3-pointers: made shots
averaged 53° and missed shots 48° (p = 0.002).

We can approximate it using the shoulder and wrist at the release frame:

`degrees(atan2(shoulder_y - wrist_y, abs(wrist_x - shoulder_x)))`

The study doesn't say which body points it used, so this is our own approximation. Release
angle isn't in the MVP plan (elbow angle and stance), so we only add it if the elbow angle
works well.

## 3. Stance and foot placement

We didn't find a numeric stance range in any of the sources.

- The main study [1] reports ankle angle and heel height, but not stance width or foot
  position.
- A study of 11 college women [3] compared three foot placements: shooting-side foot in
  front, even, or behind. Shooting percentages were 58.26%, 62.03% and 71.43%, and the
  authors found no significant difference. Only 21 of the 330 shots used the "behind"
  placement, and the paper gives no stance width.

So there's no research-backed "correct stance" for us to enforce. For the MVP we suggest:

- Report which foot placement a player used on each shot, from the side view, without
  calling any of them wrong.
- Give feedback on how consistent the placement is across a session.
- Skip stance width. It can't be measured from a side view, and we aren't filming from the
  front.

## How the feedback works

We use the standard deviation to decide how to label a measurement:

| How far from the average | Label | Example message |
|---|---|---|
| Within 1 standard deviation | In range | "Elbow angle: within the typical range." |
| Between 1 and 2 | Borderline | "Elbow angle: slightly outside the typical range." |
| More than 2 | Outside | "Elbow angle: outside the typical range, check your set position." |

Borderline bands: elbow 41 to 78° (2-point) and 40 to 77° (3-point), release 38 to 70°
(2-point) and 40 to 65° (3-point).

**Why the feedback is worded softly:** the two groups overlap a lot. The non-proficient
elbow average (64.65°) falls inside the proficient range (50 to 69°). In the study [1], a
model using elbow angle, elbow height and release angle picked the right group for only
62.1% of 2-point shooters. So our messages say "outside the typical range of proficient
shooters," not "wrong form." The coach review in the Testing phase will show whether our
feedback matches what an expert would say.

## Camera setup

- Side view of the shooting arm, camera on a tripod, same distance and height every time.
- 30 fps or better. The study used 30 fps side-view video [1].
- Good lighting and fitted clothes, so the elbow and wrist are easy to see.
- MediaPipe's accuracy depends on the camera angle and the movement [4], so we keep the setup
  fixed and check the tracking by eye before trusting the angles. The recording guidelines in
  `data/README.md` cover this.

## Limits of the research

- The main study used 29 recreational college-aged men, all right-handed, in a lab with no
  defender. The ranges may not apply to women, kids, or very experienced players.
- "Proficient" was defined by shooting percentage, nothing else.
- The angles were measured from video in Kinovea software. MediaPipe estimates body points
  automatically, so its numbers may come out a bit different.
- The made-versus-missed study [2] looks like it used the same group of people as [1] (same
  number of participants, same average height, weight and age, same cameras and software). We
  treat it as extra support, not as a separate confirmation.

## To do

- [ ] Pick the frame for the elbow measurement (for example, the first frame of upward
  movement after the lowest point of the dip). Check that our hand-measured angles at that
  frame land near 59 ± 9°. If they don't, our frame or camera view differs from the study.
- [ ] Decide which arm to use for left-handed and right-handed shooters.
- [ ] Decide whether release angle is in scope.
- [ ] Decide the stance approach: foot placement and consistency only, or drop stance
  feedback from the MVP.
- [ ] After the validation set (10 to 20 hand-measured frames), compare MediaPipe's angles to
  our hand measurements and update this doc with our own numbers.

## Sources

[1] D. Cabarkapa, A. C. Fry, D. V. Cabarkapa, C. A. Myers, G. T. Jones, and M. A. Deane,
"Kinetic and kinematic characteristics of proficient and non-proficient 2-point and 3-point
basketball shooters," *Sports*, vol. 10, no. 1, p. 2, Dec. 2021, doi:
10.3390/sports10010002. (This is reference [4] in our proposal. The proposal leaves out the
sixth author, M. A. Deane.)

[2] "Differences in Biomechanical Characteristics between Made and Missed Jump Shots in Male
Basketball Players," *Biomechanics*, vol. 2, no. 3, pp. 352-360, 2022. (Add the authors from
the paper before citing.)

[3] C. Q. Williams, L. Webster, F. Spaniol, and R. Bonnette, "The effect of foot placement on
the jump shot accuracy of NCAA Division I basketball players," *The Sport Journal*. (Add the
year from the article page before citing.)

[4] S. Dill et al., "Accuracy evaluation of MediaPipe Pose for physical exercise analysis,"
*Curr. Dir. Biomed. Eng.*, vol. 9, no. 1, pp. 563-566, Sep. 2023, doi: 10.1515/cdbme-2023-1141.
(This is reference [6] in our proposal. Only the abstract was checked: accuracy depends on
the camera angle and the exercise, and is high under good conditions. Check the title
against the paper itself, because an index page lists it as "Accuracy Evaluation of 3D Pose
Estimation with MediaPipe Pose for Physical Exercises.")
