"""Pure combat rules (no pygame). Boxes are (left, top, right, bottom)."""
from . import config


def hurtbox(f):
    half = config.FIGHTER_W / 2
    return (f.x - half, f.y - config.FIGHTER_H, f.x + half, f.y)


def attack_hitbox(f):
    near = f.x + f.facing * config.FIGHTER_W / 2
    far = near + f.facing * config.ATTACK_RANGE
    left, right = sorted((near, far))
    return (left, f.y - config.FIGHTER_H * 0.8, right, f.y - config.FIGHTER_H * 0.3)


def boxes_overlap(a, b) -> bool:
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def resolve_attack(attacker, defender) -> str:
    """Returns 'none', 'hit' or 'blocked'. Applies damage as a side effect."""
    if not attacker.attack_active or attacker.hit_landed or defender.is_ko:
        return "none"
    if not boxes_overlap(attack_hitbox(attacker), hurtbox(defender)):
        return "none"
    attacker.hit_landed = True
    blocked = defender.blocking and defender.facing == -attacker.facing
    defender.receive_hit(config.ATTACK_DAMAGE, blocked)
    return "blocked" if blocked else "hit"


def face_each_other(a, b) -> None:
    """Grounded, non-KO fighters turn toward the opponent unless mid-swing."""
    for f, other in ((a, b), (b, a)):
        swing_in_progress = f.attacking and f.attack_time > 0
        if f.on_ground and not swing_in_progress and not f.is_ko:
            f.facing = 1 if other.x >= f.x else -1


def step_fight(a, b, actions_a, actions_b, dt):
    """One frame of a two-fighter fight. Returns [(attacker, result), ...]."""
    a.update(actions_a, dt)
    b.update(actions_b, dt)
    face_each_other(a, b)
    events = []
    for attacker, defender in ((a, b), (b, a)):
        result = resolve_attack(attacker, defender)
        if result != "none":
            events.append((attacker, result))
    return events