# Data

Keep videos in `data/raw/` and out of git. Get permission before recording players
and sharing clips in the private team Google Drive folder.

## Recording guidelines

- Use a steady camera with a side view of the shooting arm.
- Keep the whole body visible, including both feet and the hand during follow-through.
- Use good lighting and aim for 1080p at 30 frames per second.
- Record one shot per clip, about 3 to 5 seconds, including setup and follow-through.
- Keep the camera position consistent and note the shooting distance.
- Aim for 10 to 15 sample clips.

## File naming

Use `<player_id>_<session>_<shot_number>.mp4`, such as `p01_s01_01.mp4`.
Use player IDs instead of names and keep the original video extension.

## Quality checks

Check that each clip plays correctly, shows the full shot, and is clear enough to see
the joints. Note any hidden joints, since a side view may hide one foot. Pose tracking
will be checked later.

Keep this simple log with the videos in the private folder:

| Clip | Shooting hand | Distance (ft) | Status | Notes |
|---|---|---|---|---|

Use `Pending review`, `Ready for pose testing`, or `Re-record` as the status.

## Validation set (`data/validation/`)

Store small hand-measured angle files here for comparison with system results.
Use the columns `clip,frame,elbow_angle_manual`, with angles in degrees, and note
whether frame numbering starts at 0 or 1. Keep videos and screenshots out of git.
