# Data

Videos are large and stay out of git. Share them through a team Google Drive folder and
note the folder link in the team chat. Put your local copy in `data/raw/`.

## Recording guidelines (keeps the data comparable)

- Camera on a tripod, **side view** of the shooting arm, hip to hand height in frame.
- Same distance and angle for every clip. Note the distance in the filename.
- Good lighting, plain background if possible, player in fitted clothing.
- 1080p at 30 fps or better. Landscape orientation.
- One shot per clip, about 3 to 5 seconds, starting before the player lifts the ball.
- Aim for 10 to 15 clips, and include a few with clearly poor form for contrast.

## Naming

`<player>_<form>_<distance>_<number>.mp4`, for example `hector_good_10ft_01.mp4`.

## Validation set (`data/validation/`)

Small, committed files used to test measurement accuracy. For a handful of frames, record
the hand-measured elbow angle (protractor or a free angle tool on a screenshot) next to
the clip name and frame number. Suggested columns: `clip,frame,elbow_angle_manual`.
