"""Round/match flow. Pure logic, no pygame."""
from enum import Enum, auto

from . import config
from .combat import step_fight
from .fighter import Fighter

P1_START_X, P2_START_X = 300, 900


class Phase(Enum):
    INTRO = auto()
    FIGHT = auto()
    ROUND_END = auto()
    MATCH_OVER = auto()


def _reset(fighter, x, facing):
    """Restore a fighter to its starting state in place (AI keeps its reference)."""
    fighter.__dict__.update(vars(Fighter(x=x, facing=facing)))


class Match:
    def __init__(self, p1, p2, rounds_to_win=2, round_time=60.0,
                 intro_time=1.5, end_pause=2.0):
        self.p1, self.p2 = p1, p2
        self.rounds_to_win = rounds_to_win
        self.round_time = round_time
        self.intro_time = intro_time
        self.end_pause = end_pause
        self.restart()

    def restart(self):
        self.wins = [0, 0]
        self.round_no = 1
        self.round_winner = None     # 0 = p1, 1 = p2, None = draw
        self.match_winner = None
        self.end_reason = ""         # "KO", "TIME" or "DRAW"
        self._start_round()

    def _start_round(self):
        _reset(self.p1, P1_START_X, 1)
        _reset(self.p2, P2_START_X, -1)
        self.phase = Phase.INTRO
        self.timer = self.intro_time
        self.time_left = self.round_time
        self.round_winner = None
        self.end_reason = ""

    def _finish_round(self, winner, reason):
        self.round_winner = winner
        self.end_reason = reason
        if winner is not None:
            self.wins[winner] += 1
            if self.wins[winner] >= self.rounds_to_win:
                self.match_winner = winner
        self.phase = Phase.ROUND_END
        self.timer = self.end_pause

    def _check_round_over(self):
        k1, k2 = self.p1.is_ko, self.p2.is_ko
        if k1 and k2:
            self._finish_round(None, "DRAW")
        elif k1 or k2:
            self._finish_round(1 if k1 else 0, "KO")
        elif self.time_left <= 0:
            if self.p1.health > self.p2.health:
                self._finish_round(0, "TIME")
            elif self.p2.health > self.p1.health:
                self._finish_round(1, "TIME")
            else:
                self._finish_round(None, "DRAW")

    def update(self, actions1, actions2, dt):
        """Advance one frame. Returns combat events (empty outside FIGHT)."""
        events = []
        if self.phase is Phase.INTRO:
            self.timer -= dt
            if self.timer <= 0:
                self.phase = Phase.FIGHT
        elif self.phase is Phase.FIGHT:
            events = step_fight(self.p1, self.p2, actions1, actions2, dt)
            self.time_left = max(0.0, self.time_left - dt)
            self._check_round_over()
        elif self.phase is Phase.ROUND_END:
            self.p1.update(set(), dt)      # let falling fighters land
            self.p2.update(set(), dt)
            self.timer -= dt
            if self.timer <= 0:
                if self.match_winner is not None:
                    self.phase = Phase.MATCH_OVER
                else:
                    self.round_no += 1
                    self._start_round()
        return events