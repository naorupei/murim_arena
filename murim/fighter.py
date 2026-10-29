from dataclasses import dataclass

from . import config
from .actions import Action


@dataclass
class Fighter:
    x: float = 300.0
    y: float = float(config.GROUND_Y)   # y of the feet
    vy: float = 0.0
    facing: int = 1                     # +1 right, -1 left
    on_ground: bool = True
    health: int = config.MAX_HEALTH
    attack_time: float = -1.0           # < 0 means "not attacking"
    hit_landed: bool = False            # a swing can only hit once
    blocking: bool = False
    stun_time: float = 0.0

    # --- state queries -------------------------------------------------
    @property
    def is_ko(self) -> bool:
        return self.health <= 0

    @property
    def attacking(self) -> bool:
        return self.attack_time >= 0

    @property
    def attack_active(self) -> bool:
        return (
            self.attacking
            and config.ATTACK_STARTUP <= self.attack_time
            < config.ATTACK_STARTUP + config.ATTACK_ACTIVE
        )

    @property
    def stunned(self) -> bool:
        return self.stun_time > 0

    # --- combat --------------------------------------------------------
    def receive_hit(self, damage: int, blocked: bool) -> None:
        if self.is_ko:
            return
        if blocked:
            self.health -= max(1, round(damage * config.BLOCK_CHIP))
        else:
            self.health -= damage
            self.stun_time = config.HIT_STUN
            self.attack_time = -1.0          # a clean hit interrupts a swing
        self.health = max(0, self.health)
        if self.is_ko:
            self.attack_time = -1.0
            self.blocking = False

    # --- per-frame update ----------------------------------------------
    def update(self, actions: set, dt: float) -> None:
        """Advance one frame. `actions` is a set of Action values."""
        if self.stun_time > 0:
            self.stun_time = max(0.0, self.stun_time - dt)
        if self.attacking:
            self.attack_time += dt
            if self.attack_time >= config.ATTACK_TOTAL:
                self.attack_time = -1.0
                self.hit_landed = False

        can_act = not self.is_ko and not self.stunned and not self.attacking
        self.blocking = can_act and self.on_ground and Action.BLOCK in actions
        can_move = can_act and not self.blocking

        vx = 0.0
        if can_move:
            if Action.LEFT in actions:
                vx -= config.WALK_SPEED
            if Action.RIGHT in actions:
                vx += config.WALK_SPEED
            if vx != 0:
                self.facing = 1 if vx > 0 else -1
            if Action.JUMP in actions and self.on_ground:
                self.vy = -config.JUMP_SPEED
                self.on_ground = False
            if Action.ATTACK in actions and self.on_ground:
                self.attack_time = 0.0
                self.hit_landed = False
                vx = 0.0                     # feet planted while swinging

        self.x += vx * dt
        self.x = max(config.ARENA_LEFT, min(config.ARENA_RIGHT, self.x))

        if not self.on_ground:
            self.vy += config.GRAVITY * dt
            self.y += self.vy * dt
            if self.y >= config.GROUND_Y:
                self.y = float(config.GROUND_Y)
                self.vy = 0.0
                self.on_ground = True