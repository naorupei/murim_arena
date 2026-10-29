from murim import config
from murim.actions import Action
from murim.fighter import Fighter
from murim.match import Match, Phase

DT = 1 / 60


def advance(m, seconds, a1=None, a2=None):
    for _ in range(int(seconds / DT) + 1):
        m.update(a1 or set(), a2 or set(), DT)


def start_fight(m):
    advance(m, m.intro_time + 0.1)
    assert m.phase is Phase.FIGHT


def make():
    return Match(Fighter(), Fighter())


def test_match_starts_in_intro_with_fighters_placed():
    m = make()
    assert m.phase is Phase.INTRO
    assert m.wins == [0, 0] and m.round_no == 1
    assert m.p1.x == 300 and m.p2.x == 900 and m.p2.facing == -1


def test_input_ignored_during_intro():
    m = make()
    m.update({Action.RIGHT}, set(), DT)
    assert m.p1.x == 300


def test_intro_becomes_fight():
    m = make()
    start_fight(m)


def test_ko_awards_round_to_survivor():
    m = make()
    start_fight(m)
    m.p2.health = 0
    m.update(set(), set(), DT)
    assert m.phase is Phase.ROUND_END
    assert m.round_winner == 0 and m.wins == [1, 0]
    assert m.end_reason == "KO"


def test_timeout_awards_round_to_higher_health():
    m = make()
    start_fight(m)
    m.p1.health = 50
    m.time_left = 0.001
    m.update(set(), set(), DT)
    assert m.round_winner == 1 and m.end_reason == "TIME"
    assert m.wins == [0, 1]


def test_timeout_with_equal_health_is_a_draw():
    m = make()
    start_fight(m)
    m.time_left = 0.001
    m.update(set(), set(), DT)
    assert m.round_winner is None and m.wins == [0, 0]
    assert m.phase is Phase.ROUND_END


def test_double_ko_is_a_draw():
    m = make()
    start_fight(m)
    m.p1.health = 0
    m.p2.health = 0
    m.update(set(), set(), DT)
    assert m.round_winner is None and m.wins == [0, 0]


def test_next_round_resets_fighters_and_keeps_score():
    m = make()
    start_fight(m)
    m.p2.health = 0
    m.update(set(), set(), DT)
    advance(m, m.end_pause + 0.05)
    assert m.phase is Phase.INTRO and m.round_no == 2
    assert m.wins == [1, 0]
    assert m.p2.health == config.MAX_HEALTH and not m.p2.is_ko


def test_first_to_two_wins_the_match():
    m = make()
    for _ in range(2):
        start_fight(m)
        m.p2.health = 0
        m.update(set(), set(), DT)
        advance(m, m.end_pause + 0.05)
    assert m.match_winner == 0
    assert m.phase is Phase.MATCH_OVER