from murim import config
from murim.actions import Action
from murim.combat import resolve_attack, step_fight
from murim.fighter import Fighter

DT = 1 / 60
IN_ACTIVE_WINDOW = config.ATTACK_STARTUP + 0.01


def swing(attacker, defender, defender_actions=None, frames=60):
    """Attacker presses ATTACK on frame 0 only. Returns the attacker's results."""
    results = []
    for i in range(frames):
        a_actions = {Action.ATTACK} if i == 0 else set()
        events = step_fight(attacker, defender, a_actions,
                            defender_actions or set(), DT)
        results += [r for who, r in events if who is attacker]
    return results


def test_attack_has_startup_before_active():
    a = Fighter(x=300)
    a.update({Action.ATTACK}, DT)
    assert a.attacking and not a.attack_active


def test_attack_ends_after_total_duration():
    a = Fighter(x=300)
    a.update({Action.ATTACK}, DT)
    for _ in range(60):
        a.update(set(), DT)
    assert not a.attacking


def test_hit_in_range_deals_damage_and_stuns():
    a, d = Fighter(x=300), Fighter(x=400)
    events = []
    for i in range(60):
        events = step_fight(a, d, {Action.ATTACK} if i == 0 else set(), set(), DT)
        if events:
            break
    assert [r for _, r in events] == ["hit"]
    assert d.health == config.MAX_HEALTH - config.ATTACK_DAMAGE
    assert d.stunned


def test_out_of_range_misses():
    a, d = Fighter(x=300), Fighter(x=700)
    assert swing(a, d) == []
    assert d.health == config.MAX_HEALTH


def test_one_swing_hits_once():
    a, d = Fighter(x=300), Fighter(x=400)
    assert swing(a, d) == ["hit"]
    assert d.health == config.MAX_HEALTH - config.ATTACK_DAMAGE


def test_block_reduces_damage_to_chip():
    a, d = Fighter(x=300), Fighter(x=400)
    assert swing(a, d, defender_actions={Action.BLOCK}) == ["blocked"]
    chip = round(config.ATTACK_DAMAGE * config.BLOCK_CHIP)
    assert d.health == config.MAX_HEALTH - chip
    assert not d.stunned


def test_block_from_behind_does_not_work():
    a = Fighter(x=300, facing=1)
    a.attack_time = IN_ACTIVE_WINDOW
    d = Fighter(x=400, facing=1, blocking=True)   # facing away from attacker
    assert resolve_attack(a, d) == "hit"
    assert d.health == config.MAX_HEALTH - config.ATTACK_DAMAGE


def test_jumping_defender_above_hitbox_is_not_hit():
    a = Fighter(x=300)
    a.attack_time = IN_ACTIVE_WINDOW
    d = Fighter(x=400, y=config.GROUND_Y - 200, on_ground=False)
    assert resolve_attack(a, d) == "none"


def test_ko_at_zero_health_and_never_negative():
    a, d = Fighter(x=300), Fighter(x=400, health=5)
    swing(a, d)
    assert d.health == 0 and d.is_ko


def test_ko_fighter_ignores_input():
    f = Fighter(x=300, health=0)
    f.update({Action.RIGHT, Action.ATTACK}, DT)
    assert f.x == 300 and not f.attacking


def test_hit_interrupts_defenders_attack():
    a = Fighter(x=300)
    d = Fighter(x=400)
    d.attack_time = config.ATTACK_STARTUP + config.ATTACK_ACTIVE + 0.01  # recovery
    for i in range(60):
        events = step_fight(a, d, {Action.ATTACK} if i == 0 else set(), set(), DT)
        if events:
            break
    assert d.stunned and not d.attacking


def test_stunned_fighter_cannot_move():
    f = Fighter(x=400, stun_time=0.3)
    f.update({Action.RIGHT}, DT)
    assert f.x == 400