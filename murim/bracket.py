from enum import Enum

from murim.ai import DIFFICULTY, SimpleAI
from murim.fighter import Fighter
from murim.match import Match, Phase


class Stage(Enum):
    SEMI = "SEMIFINAL"
    FINAL = "FINAL"
    DONE = "DONE"


def level_names():
    return list(DIFFICULTY)


def pick(name):
    """Difficulty settings by name, falling back to the first level if missing."""
    names = level_names()
    return DIFFICULTY.get(name, DIFFICULTY[names[0]])


def simulate_cpu_match(diff_a, diff_b, dt=1 / 60, max_steps=60 * 600):
    """Play AI vs AI with no window. Returns 0 if A wins, 1 if B wins."""
    a, b = Fighter(), Fighter()
    match = Match(a, b)
    ai_a = SimpleAI(a, b, **diff_a)
    ai_b = SimpleAI(b, a, **diff_b)
    steps = 0
    while match.phase is not Phase.MATCH_OVER and steps < max_steps:
        match.update(ai_a.think(dt), ai_b.think(dt), dt)
        steps += 1
    if match.match_winner in (0, 1):
        return match.match_winner
    return 0 if a.health >= b.health else 1  # safety net if the cap is hit


class Bracket:
    def __init__(self, level=0):
        names = level_names()
        self.level = max(0, min(level, len(names) - 1))
        self.semi_diff = DIFFICULTY[names[self.level]]
        self.final_diff = DIFFICULTY[names[min(self.level + 1, len(names) - 1)]]
        self.stage = Stage.SEMI
        self.opponent_name = "LEE"
        self.opponent_diff = self.semi_diff
        self.cpu_winner = None
        self.champion = None
        self.history = []

    @property
    def over(self):
        return self.stage is Stage.DONE

    @property
    def eliminated(self):
        return self.over and self.champion != "YOU"

    def report_player_result(self, player_won):
        if self.stage is Stage.DONE:
            return
        verb = "beat" if player_won else "lost to"
        if self.stage is Stage.SEMI:
            self.history.append(f"Semifinal: YOU {verb} {self.opponent_name}")
            if not player_won:
                self.stage = Stage.DONE
                return
            a_won = simulate_cpu_match(self.semi_diff, self.semi_diff) == 0
            self.cpu_winner = "KANG" if a_won else "BAEK"
            self.history.append(f"Semifinal: {self.cpu_winner} advanced")
            self.opponent_name = self.cpu_winner
            self.opponent_diff = self.final_diff
            self.stage = Stage.FINAL
        else:  # FINAL
            self.history.append(f"Final: YOU {verb} {self.opponent_name}")
            self.champion = "YOU" if player_won else self.opponent_name
            self.stage = Stage.DONE