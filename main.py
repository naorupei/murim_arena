import math

import pygame

from murim import combat, config
from murim.ai import DIFFICULTY, SimpleAI
from murim.fighter import Fighter
from murim.keyboard_input import read_keyboard_actions
from murim.match import Match, Phase

DIFFICULTY_NAME = "easy"


def new_game():
    player, enemy = Fighter(), Fighter()
    match = Match(player, enemy)
    ai = SimpleAI(enemy, player, **DIFFICULTY[DIFFICULTY_NAME])
    return player, enemy, match, ai


def draw_fighter(screen, f, color):
    rect = pygame.Rect(0, 0, config.FIGHTER_W, config.FIGHTER_H)
    rect.midbottom = (int(f.x), int(f.y))
    if f.is_ko:
        color = (70, 70, 70)
    elif f.stunned:
        color = (230, 230, 230)
    pygame.draw.rect(screen, color, rect)
    pygame.draw.circle(screen, (240, 240, 240),
                       (rect.centerx + f.facing * 18, rect.top + 30), 6)
    if f.blocking:
        pygame.draw.rect(screen, (80, 160, 255), rect.inflate(12, 12), 3)
    if f.attack_active:  # debug overlay of the live hitbox
        l, t, r, b = combat.attack_hitbox(f)
        pygame.draw.rect(screen, (255, 220, 60),
                         pygame.Rect(int(l), int(t), int(r - l), int(b - t)), 2)


def draw_health(screen, f, left, color):
    outline = pygame.Rect(left, 50, 400, 22)
    pygame.draw.rect(screen, (40, 40, 40), outline)
    width = int(400 * f.health / config.MAX_HEALTH)
    pygame.draw.rect(screen, color, pygame.Rect(left, 50, width, 22))
    pygame.draw.rect(screen, (200, 200, 200), outline, 2)


def draw_pips(screen, wins, left, needed, color):
    for i in range(needed):
        fill = 0 if i < wins else 3
        pygame.draw.circle(screen, color, (left + 12 + i * 30, 90), 10, fill)


def centered(screen, font, text, y, color):
    surf = font.render(text, True, color)
    screen.blit(surf, surf.get_rect(center=(config.WIDTH // 2, y)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))
    pygame.display.set_caption("MURIM ARENA - M4")
    font = pygame.font.SysFont(None, 28)
    big = pygame.font.SysFont(None, 72)
    clock = pygame.time.Clock()

    player, enemy, match, ai = new_game()
    banner, banner_t = "", 0.0

    running = True
    while running:
        dt = min(clock.tick(config.FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                player, enemy, match, ai = new_game()

        for attacker, result in match.update(
                read_keyboard_actions(), ai.think(dt), dt):
            banner, banner_t = result.upper(), 0.6
        banner_t = max(0.0, banner_t - dt)

        screen.fill((18, 20, 28))
        pygame.draw.line(screen, (90, 80, 70), (0, config.GROUND_Y),
                         (config.WIDTH, config.GROUND_Y), 4)
        draw_fighter(screen, enemy, (40, 80, 170))
        draw_fighter(screen, player, (150, 30, 40))
        draw_health(screen, player, 60, (190, 40, 50))
        draw_health(screen, enemy, config.WIDTH - 460, (60, 110, 200))
        draw_pips(screen, match.wins[0], 60, match.rounds_to_win, (190, 40, 50))
        draw_pips(screen, match.wins[1], config.WIDTH - 460,
                  match.rounds_to_win, (60, 110, 200))
        centered(screen, big, str(math.ceil(match.time_left)), 60, (230, 230, 230))

        hud = (f"FPS {clock.get_fps():.0f} | A/D move, W jump, J attack, "
               f"K block, R restart, Esc quit")
        screen.blit(font.render(hud, True, (200, 200, 200)), (16, 12))
        if banner_t > 0 and match.phase is Phase.FIGHT:
            centered(screen, big, banner, 140, (255, 220, 60))

        if match.phase is Phase.INTRO:
            centered(screen, big, f"ROUND {match.round_no}", 300, (255, 220, 60))
        elif match.phase is Phase.ROUND_END:
            if match.round_winner is None:
                msg = "DRAW"
            elif match.round_winner == 0:
                msg = f"{match.end_reason}! YOU WIN THE ROUND"
            else:
                msg = f"{match.end_reason}! ENEMY WINS THE ROUND"
            centered(screen, big, msg, 300, (255, 120, 80))
        elif match.phase is Phase.MATCH_OVER:
            msg = "VICTORY" if match.match_winner == 0 else "DEFEAT"
            centered(screen, big, msg, 280, (255, 220, 60))
            centered(screen, font, "press R to play again", 340, (220, 220, 220))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()