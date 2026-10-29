import random

from murim import config
from murim.actions import Action
from murim.ai import SimpleAI
from murim.combat import step_fight
from murim.fighter import Fighter

DT = 1 / 60


def make(me_x, opp_x, **kw):
    me, opp = Fighter(x=me_x), Fighter(x=opp_x)
    return me, opp, SimpleAI(me, opp, rng=random.Random(1), **kw)


def test_approaches_when_far_to_the_left():
    me, opp, ai = make(700, 300)
    assert ai.think(DT) == {Action.LEFT}


def test_approaches_when_far_to_the_right():
    me, opp, ai = make(300, 700)
    assert ai.think(DT) == {Action.RIGHT}


def test_attacks_when_in_range():
    me, opp, ai = make(400, 300)
    assert ai.think(DT) == {Action.ATTACK}


def test_does_not_attack_out_of_range():
    me, opp, ai = make(800, 300)
    assert Action.ATTACK not in ai.think(DT)


def test_ko_states_produce_no_actions():
    me, opp, ai = make(400, 300)
    me.health = 0
    assert ai.think(DT) == set()
    me.health = config.MAX_HEALTH
    opp.health = 0
    assert ai.think(DT) == set()


def test_blocks_incoming_swing_when_chance_is_certain():
    me, opp, ai = make(400, 300, block_chance=1.0)
    opp.attack_time = 0.01                  # opponent is mid-swing
    actions = [ai.think(DT) for _ in range(10)]
    assert {Action.BLOCK} in actions
    assert actions[-1] == {Action.BLOCK}


def test_never_blocks_when_chance_is_zero():
    me, opp, ai = make(400, 300, block_chance=0.0)
    opp.attack_time = 0.01
    for _ in range(10):
        assert Action.BLOCK not in ai.think(DT)


def test_integration_ai_defeats_idle_player():
    player, enemy = Fighter(x=300), Fighter(x=900, facing=-1)
    ai = SimpleAI(enemy, player, rng=random.Random(42))
    for _ in range(60 * 60):                # up to 60 simulated seconds
        step_fight(player, enemy, set(), ai.think(DT), DT)
        if player.is_ko:
            break
    assert player.is_ko