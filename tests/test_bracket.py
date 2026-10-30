import random

from murim import bracket as br
from murim.ai import DIFFICULTY


def test_semifinal_win_advances_to_final(monkeypatch):
    monkeypatch.setattr(br, "simulate_cpu_match", lambda *a, **k: 1)
    b = br.Bracket()
    b.report_player_result(True)
    assert b.stage is br.Stage.FINAL
    assert b.opponent_name == "BAEK"
    assert not b.over


def test_semifinal_loss_eliminates():
    b = br.Bracket()
    b.report_player_result(False)
    assert b.over and b.eliminated
    assert b.champion is None


def test_win_both_rounds_makes_you_champion(monkeypatch):
    monkeypatch.setattr(br, "simulate_cpu_match", lambda *a, **k: 0)
    b = br.Bracket()
    b.report_player_result(True)
    b.report_player_result(True)
    assert b.over and b.champion == "YOU" and not b.eliminated


def test_final_loss_crowns_the_opponent(monkeypatch):
    monkeypatch.setattr(br, "simulate_cpu_match", lambda *a, **k: 0)
    b = br.Bracket()
    b.report_player_result(True)
    b.report_player_result(False)
    assert b.eliminated and b.champion == "KANG"


def test_report_after_done_is_ignored():
    b = br.Bracket()
    b.report_player_result(False)
    b.report_player_result(True)
    assert b.eliminated and len(b.history) == 1


def test_cpu_match_terminates_with_a_winner():
    random.seed(1)
    assert br.simulate_cpu_match(br.pick("easy"), br.pick("easy")) in (0, 1)
def test_level_selects_difficulty_names(monkeypatch):
    monkeypatch.setattr(br, "simulate_cpu_match", lambda *a, **k: 0)
    names = list(DIFFICULTY)
    b = br.Bracket(level=0)
    assert b.opponent_diff == DIFFICULTY[names[0]]
    b.report_player_result(True)
    assert b.opponent_diff == DIFFICULTY[names[min(1, len(names) - 1)]]


def test_level_is_clamped():
    names = list(DIFFICULTY)
    assert br.Bracket(level=99).opponent_diff == DIFFICULTY[names[-1]]
    assert br.Bracket(level=-5).opponent_diff == DIFFICULTY[names[0]]