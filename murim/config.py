WIDTH, HEIGHT = 1280, 720
FPS = 60
GROUND_Y = 600          # y coordinate of the floor (feet position)
ARENA_LEFT, ARENA_RIGHT = 60, 1220

WALK_SPEED = 320.0      # px/second
JUMP_SPEED = 780.0      # initial upward px/second
GRAVITY = 2000.0        # px/second^2

FIGHTER_W, FIGHTER_H = 70, 160

MAX_HEALTH = 100

ATTACK_STARTUP = 0.10     # seconds before the hitbox becomes active
ATTACK_ACTIVE = 0.10      # seconds the hitbox is live
ATTACK_RECOVERY = 0.20    # seconds of vulnerability after
ATTACK_TOTAL = ATTACK_STARTUP + ATTACK_ACTIVE + ATTACK_RECOVERY
ATTACK_DAMAGE = 10
ATTACK_RANGE = 90         # px the hitbox extends beyond the body

HIT_STUN = 0.30           # seconds a clean hit freezes the victim
BLOCK_CHIP = 0.20         # fraction of damage that gets through a block