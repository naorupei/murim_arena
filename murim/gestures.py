"""Hand landmarks -> game Actions. Pure logic, no camera or pygame.

`landmarks` is a list of 21 (x, y) pairs in MediaPipe's normalized image
coordinates (origin top-left, y grows downward), already mirrored so that
moving your hand to your right increases x.
"""
import math

from .actions import Action

WRIST = 0
PALM = 9                                   # middle-finger base joint
MIDDLE_TIP = 12
# (pip joint, tip) for index, middle, ring, pinky
FINGERS = ((6, 8), (10, 12), (14, 16), (18, 20))

LEFT_ZONE = 0.40      # palm x below this -> LEFT
RIGHT_ZONE = 0.60     # palm x above this -> RIGHT
UP_MARGIN = 0.05      # middle fingertip must be this far above the wrist


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def extended_fingers(landmarks):
    """Returns four booleans: index, middle, ring, pinky."""
    wrist = landmarks[WRIST]
    return [_dist(landmarks[tip], wrist) > _dist(landmarks[pip], wrist)
            for pip, tip in FINGERS]


def points_up(landmarks) -> bool:
    return landmarks[MIDDLE_TIP][1] < landmarks[WRIST][1] - UP_MARGIN


def classify_pose(landmarks):
    """Returns 'fist', 'sword', 'three', 'open' or 'other'."""
    index, middle, ring, pinky = extended_fingers(landmarks)
    if not any((index, middle, ring, pinky)):
        return "fist"
    if index and middle and not ring and not pinky:
        return "sword"
    if index and middle and ring and not pinky and points_up(landmarks):
        return "three"
    if index and middle and ring and pinky:
        return "open"
    return "other"


def actions_from_landmarks(landmarks) -> set:
    if not landmarks:
        return set()
    pose = classify_pose(landmarks)
    if pose == "fist":
        return {Action.BLOCK}
    if pose == "sword":
        return {Action.ATTACK}
    if pose not in ("open", "three"):
        return set()
    x = landmarks[PALM][0]
    actions = set()
    if x < LEFT_ZONE:
        actions.add(Action.LEFT)
    elif x > RIGHT_ZONE:
        actions.add(Action.RIGHT)
    if pose == "three":
        actions.add(Action.JUMP)
    return actions