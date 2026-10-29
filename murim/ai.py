"""Simple rule-based opponent. Pure logic, no pygame."""
import random

from . import config
from .actions import Action

STRIKE_DIST = config.FIGHTER_W / 2 + config.ATTACK_RANGE - 15   # 110 px
TOO_CLOSE = 70
DIFFICULTY = {
    "easy":   dict(block_chance=0.10, reaction=0.09,
                   cooldown_range=(1.5, 2.5), engage_delay=0.6),
    "normal": dict(block_chance=0.35, reaction=0.07,
                   cooldown_range=(0.8, 1.6), engage_delay=0.3),
    "hard":   dict(block_chance=0.50, reaction=0.05,
                   cooldown_range=(0.5, 1.2), engage_delay=0.0),
}

class SimpleAI:
    def __init__(self, me, opponent, rng=None, block_chance=0.5,reaction=0.05, cooldown_range=(0.5, 1.2), engage_delay=0.0):
        self.me = me
        self.opp = opponent
        self.rng = rng or random.Random()
        self.block_chance = block_chance
        self.reaction = reaction            # must stay < ATTACK_STARTUP to block in time
        self.cooldown_range = cooldown_range
        self._cooldown = 0.0
        self._opp_was_attacking = False
        self._plan_block = False
        self._react_left = 0.0
        self.engage_delay = engage_delay
        self._engage_left = 0.0

    def think(self, dt: float) -> set:
        me, opp = self.me, self.opp
        if me.is_ko or opp.is_ko:
            return set()

        self._cooldown = max(0.0, self._cooldown - dt)
        dist = abs(opp.x - me.x)
        toward = Action.RIGHT if opp.x >= me.x else Action.LEFT
        away = Action.LEFT if toward == Action.RIGHT else Action.RIGHT

        # --- defence: decide once per incoming swing ---
        threatened = opp.attacking and dist <= STRIKE_DIST + 40
        if threatened and not self._opp_was_attacking:
            self._plan_block = self.rng.random() < self.block_chance
            self._react_left = self.reaction
        self._opp_was_attacking = opp.attacking
        if threatened and self._plan_block:
            if self._react_left > 0:
                self._react_left -= dt
                return set()                # "reacting": freeze briefly
            return {Action.BLOCK}

        # --- offence / movement ---
        if dist <= STRIKE_DIST:
            self._engage_left = max(0.0, self._engage_left - dt)
            can_swing = not me.stunned and not me.attacking
            if can_swing and self._cooldown <= 0 and self._engage_left <= 0:
                self._cooldown = self.rng.uniform(*self.cooldown_range)
                return {Action.ATTACK}
            if dist < TOO_CLOSE:
                return {away}
            return set()
        self._engage_left = self.engage_delay   # re-arm while approaching
        return {toward}