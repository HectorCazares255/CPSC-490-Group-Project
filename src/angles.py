"""Calculate joint angles from the pose extractor's pixel coordinates."""

import math


def elbow_angle(shoulder, elbow, wrist) -> float | None:
    """Return the inner elbow angle in degrees (0 to 180), or None if invalid.

    Each point must contain exactly two values: (x, y) in pixels; numeric
    strings from the CSV are also accepted. Use the shoulder, elbow,
    and wrist from the same arm and frame.

    Missing, non-finite, or overlapping points return None. Callers must check
    landmark visibility and select the shot frame before trusting the result.
    This measures a 2D angle, not release angle or whether the form is correct.
    """
    try:
        sx, sy = map(float, shoulder)
        ex, ey = map(float, elbow)
        wx, wy = map(float, wrist)
    except (TypeError, ValueError, OverflowError):
        return None

    if not all(math.isfinite(v) for v in (sx, sy, ex, ey, wx, wy)):
        return None

    upper_arm = (sx - ex, sy - ey)
    forearm = (wx - ex, wy - ey)
    upper_length = math.hypot(*upper_arm)
    fore_length = math.hypot(*forearm)
    if any(length == 0 or not math.isfinite(length)
           for length in (upper_length, fore_length)):
        return None

    cosine = sum(
        (a / upper_length) * (b / fore_length)
        for a, b in zip(upper_arm, forearm)
    )
    # Rounding can put the dot product slightly outside acos's valid range
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))