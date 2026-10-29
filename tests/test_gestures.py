from murim.actions import Action
from murim.gestures import actions_from_landmarks, classify_pose

# (pip, tip) landmark indices per finger, plus the knuckle (mcp) index
_FINGER_IDX = {"index": (5, 6, 8), "middle": (9, 10, 12),
               "ring": (13, 14, 16), "pinky": (17, 18, 20)}
_DX = {"index": -0.03, "middle": 0.0, "ring": 0.03, "pinky": 0.06}


def make_hand(cx, cy, extended=()):
    """Synthetic upright hand. The middle knuckle (landmark 9) sits at (cx, cy)."""
    lm = [(cx, cy + 0.15)] * 21                      # everything starts at the wrist
    lm = list(lm)
    for name, (mcp, pip, tip) in _FINGER_IDX.items():
        x = cx + _DX[name]
        lm[mcp] = (x, cy)
        lm[pip] = (x, cy - 0.07)
        lm[tip] = (x, cy - 0.20) if name in extended else (x, cy + 0.05)
    return lm


ALL = ("index", "middle", "ring", "pinky")


def test_fist_is_block():
    assert actions_from_landmarks(make_hand(0.5, 0.5)) == {Action.BLOCK}


def test_two_fingers_is_attack():
    hand = make_hand(0.5, 0.5, extended=("index", "middle"))
    assert classify_pose(hand) == "sword"
    assert actions_from_landmarks(hand) == {Action.ATTACK}


def test_open_palm_in_center_is_idle():
    assert actions_from_landmarks(make_hand(0.5, 0.5, ALL)) == set()


def test_open_palm_left_moves_left():
    assert actions_from_landmarks(make_hand(0.2, 0.5, ALL)) == {Action.LEFT}


def test_open_palm_right_moves_right():
    assert actions_from_landmarks(make_hand(0.8, 0.5, ALL)) == {Action.RIGHT}


def test_raised_open_palm_jumps_and_can_move():
    actions = actions_from_landmarks(make_hand(0.8, 0.2, ALL))
    assert actions == {Action.RIGHT, Action.JUMP}


def test_no_hand_means_no_actions():
    assert actions_from_landmarks(None) == set()


def test_unrecognized_pose_is_idle_even_off_center():
    hand = make_hand(0.2, 0.5, extended=("index",))
    assert classify_pose(hand) == "other"
    assert actions_from_landmarks(hand) == set()