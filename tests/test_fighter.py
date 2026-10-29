from murim import config
from murim.actions import Action
from murim.fighter import Fighter

DT = 1 / 60


def test_moves_right_and_faces_right():
    f = Fighter(x=300)
    f.update({Action.RIGHT}, DT)
    assert f.x > 300 and f.facing == 1


def test_moves_left_and_faces_left():
    f = Fighter(x=300)
    f.update({Action.LEFT}, DT)
    assert f.x < 300 and f.facing == -1


def test_no_input_no_horizontal_movement():
    f = Fighter(x=300)
    f.update(set(), DT)
    assert f.x == 300


def test_x_clamped_to_arena():
    f = Fighter(x=config.ARENA_RIGHT)
    f.update({Action.RIGHT}, 1.0)
    assert f.x == config.ARENA_RIGHT


def test_jump_leaves_ground_then_lands():
    f = Fighter()
    f.update({Action.JUMP}, DT)
    assert not f.on_ground and f.y < config.GROUND_Y
    for _ in range(300):          # 5 simulated seconds
        f.update(set(), DT)
    assert f.on_ground and f.y == config.GROUND_Y


def test_no_double_jump_in_air():
    f = Fighter()
    f.update({Action.JUMP}, DT)
    vy_after_first = f.vy
    f.update({Action.JUMP}, DT)
    assert f.vy > vy_after_first  # gravity only, no fresh jump impulse