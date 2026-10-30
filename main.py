import math
import sys

import pygame

from murim import combat, config
from murim.ai import DIFFICULTY, SimpleAI
from murim.bracket import Bracket
from murim.camera import GestureCamera
from murim.fighter import Fighter
from murim.keyboard_input import read_keyboard_actions
from murim.match import Match, Phase
from murim.sound import Sounds
from murim.sprites import Animator, SpriteSet, load_background

LEVEL_NAMES = list(DIFFICULTY)

GOLD = (255, 214, 90)
INK = (20, 10, 16)


def new_match(bracket):
    player, enemy = Fighter(), Fighter()
    match = Match(player, enemy)
    ai = SimpleAI(enemy, player, **bracket.opponent_diff)
    return player, enemy, match, ai


def draw_fighter(screen, f, color):
    """Fallback rectangle fighter, used when there are no sprites."""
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


def draw_hitbox(screen, f):
    if f.attack_active:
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


def outlined(screen, font, text, center, color, outline=INK, px=3):
    """Text with a dark outline and a soft drop shadow."""
    base = font.render(text, True, color)
    dark = font.render(text, True, outline)
    r = base.get_rect(center=center)
    screen.blit(dark, r.move(0, px + 5))
    for dx, dy in ((-px, 0), (px, 0), (0, -px), (0, px),
                   (-px, -px), (px, px), (-px, px), (px, -px)):
        screen.blit(dark, r.move(dx, dy))
    screen.blit(base, r)


def camera_status_line(cam):
    if cam is None:
        return "CAMERA: off (keyboard only)", (200, 200, 120)
    if cam.ok:
        hand = "hand" if cam.hand_seen else "no hand"
        return (f"CAMERA: running {cam.fps:.0f} fps | {hand} | pose {cam.pose}",
                (120, 220, 120))
    return f"CAMERA: {cam.status} -> keyboard only", (255, 120, 100)


def draw_ornament(screen, cx, y):
    pygame.draw.line(screen, GOLD, (cx - 220, y), (cx - 22, y), 2)
    pygame.draw.line(screen, GOLD, (cx + 22, y), (cx + 220, y), 2)
    pygame.draw.polygon(screen, GOLD, [(cx, y - 9), (cx + 9, y), (cx, y + 9), (cx - 9, y)])
    pygame.draw.polygon(screen, INK, [(cx, y - 9), (cx + 9, y), (cx, y + 9), (cx - 9, y)], 2)


def draw_menu(screen, font, big, title_font, level, cam, bg,
              player, enemy, player_anim, enemy_anim, dt):
    cx = config.WIDTH // 2
    if bg is not None:
        screen.blit(bg, (0, 0))
    else:
        screen.fill((18, 20, 28))
    scrim = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
    scrim.fill((10, 6, 20, 70))
    screen.blit(scrim, (0, 0))

    # the two fighters, standing idle and facing each other
    if not enemy_anim.draw(screen, enemy, dt):
        draw_fighter(screen, enemy, (40, 80, 170))
    if not player_anim.draw(screen, player, dt):
        draw_fighter(screen, player, (150, 30, 40))

    # title
    outlined(screen, title_font, "MURIM ARENA", (cx, 120), GOLD, px=4)
    draw_ornament(screen, cx, 188)
    outlined(screen, font, "FOUR-FIGHTER TOURNAMENT", (cx, 220),
             (240, 230, 205), px=2)

    # difficulty buttons
    outlined(screen, font, "CHOOSE YOUR DIFFICULTY", (cx, 290), GOLD, px=2)
    bw, bh = 380, 54
    for i, name in enumerate(LEVEL_NAMES):
        selected = i == level
        rect = pygame.Rect(0, 0, bw, bh)
        rect.center = (cx, 350 + i * 68)
        panel = pygame.Surface((bw, bh), pygame.SRCALPHA)
        fill = (150, 30, 40, 235) if selected else (20, 14, 30, 170)
        edge = GOLD if selected else (150, 130, 150, 170)
        pygame.draw.rect(panel, fill, panel.get_rect(), border_radius=14)
        pygame.draw.rect(panel, edge, panel.get_rect(),
                         3 if selected else 2, border_radius=14)
        screen.blit(panel, rect)
        label = name.upper()
        if selected:
            outlined(screen, big if False else font, label, rect.center,
                     (255, 255, 255), px=2)
            for side in (-1, 1):
                ax = rect.centerx + side * (bw // 2 + 26)
                pygame.draw.polygon(screen, GOLD, [
                    (ax - side * 10, rect.centery),
                    (ax + side * 8, rect.centery - 11),
                    (ax + side * 8, rect.centery + 11)])
        else:
            surf = font.render(label, True, (190, 180, 200))
            screen.blit(surf, surf.get_rect(center=rect.center))

    # blinking prompt
    pulse = 0.65 + 0.35 * math.sin(pygame.time.get_ticks() / 300.0)
    color = tuple(int(v * pulse) for v in (200, 230, 255))
    outlined(screen, font, "Up/Down: choose     Enter/Space: start     Esc: quit",
             (cx, config.HEIGHT - 70), color, px=2)

    text, c = camera_status_line(cam)
    screen.blit(font.render(text, True, c), (16, config.HEIGHT - 34))


def main():
    keyboard_only = "--keyboard" in sys.argv

    pygame.init()
    screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))
    pygame.display.set_caption("MURIM ARENA")
    font = pygame.font.SysFont(None, 28)
    big = pygame.font.SysFont(None, 72)
    title_font = pygame.font.SysFont("georgia,timesnewroman,times,serif",
                                     110, bold=True)
    clock = pygame.time.Clock()
    sounds = Sounds()

    cam = None
    if not keyboard_only:
        cam = GestureCamera()
        cam.start()

    bg = load_background()
    player_anim = Animator(SpriteSet("assets/images/player"))
    enemy_anim = Animator(SpriteSet("assets/images/enemy"))

    state = "MENU"
    level = 0
    bracket = Bracket(level)
    player, enemy, match, ai = new_match(bracket)
    reported = False
    banner, banner_t = "", 0.0

    running = True
    while running:
        dt = min(clock.tick(config.FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                running = False
            if event.type != pygame.KEYDOWN:
                continue

            if state == "MENU":
                if event.key in (pygame.K_UP, pygame.K_w):
                    level = max(0, level - 1)
                    sounds.play("move")
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    level = min(len(LEVEL_NAMES) - 1, level + 1)
                    sounds.play("move")
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    sounds.play("select")
                    bracket = Bracket(level)
                    player, enemy, match, ai = new_match(bracket)
                    reported = False
                    banner_t = 0.0
                    state = "PLAY"
            else:
                if event.key == pygame.K_r:
                    bracket = Bracket(level)
                    player, enemy, match, ai = new_match(bracket)
                    reported = False
                elif event.key == pygame.K_m:
                    # fresh fighters so the menu shows them standing idle
                    bracket = Bracket(level)
                    player, enemy, match, ai = new_match(bracket)
                    reported = False
                    state = "MENU"
                elif (event.key in (pygame.K_RETURN, pygame.K_SPACE)
                      and reported and not bracket.over):
                    player, enemy, match, ai = new_match(bracket)
                    reported = False

        if state == "MENU":
            draw_menu(screen, font, big, title_font, level, cam, bg,
                      player, enemy, player_anim, enemy_anim, dt)
            pygame.display.flip()
            continue

        player_actions = read_keyboard_actions()
        if cam is not None and cam.ok:
            player_actions = player_actions | cam.actions()

        for attacker, result in match.update(player_actions, ai.think(dt), dt):
            banner, banner_t = result.upper(), 0.6
            sounds.play(result)
        banner_t = max(0.0, banner_t - dt)

        if match.phase is Phase.MATCH_OVER and not reported:
            won = match.match_winner == 0
            bracket.report_player_result(won)
            sounds.play("win" if won else "lose")
            reported = True

        if bg is not None:
            screen.blit(bg, (0, 0))
        else:
            screen.fill((18, 20, 28))
            pygame.draw.line(screen, (90, 80, 70), (0, config.GROUND_Y),
                             (config.WIDTH, config.GROUND_Y), 4)
        if not enemy_anim.draw(screen, enemy, dt):
            draw_fighter(screen, enemy, (40, 80, 170))
        if not player_anim.draw(screen, player, dt):
            draw_fighter(screen, player, (150, 30, 40))
        draw_hitbox(screen, enemy)
        draw_hitbox(screen, player)

        draw_health(screen, player, 60, (190, 40, 50))
        draw_health(screen, enemy, config.WIDTH - 460, (60, 110, 200))
        draw_pips(screen, match.wins[0], 60, match.rounds_to_win, (190, 40, 50))
        draw_pips(screen, match.wins[1], config.WIDTH - 460,
                  match.rounds_to_win, (60, 110, 200))
        centered(screen, big, str(math.ceil(match.time_left)), 60, (230, 230, 230))

        if bracket.over:
            tag = "BRACKET COMPLETE"
        else:
            tag = f"{bracket.stage.value}: YOU vs {bracket.opponent_name}"
            screen.blit(font.render(bracket.opponent_name, True, (140, 170, 255)),
                        (config.WIDTH - 460, 28))
        centered(screen, font, tag, 112, (200, 200, 120))

        hud = (f"FPS {clock.get_fps():.0f} | A/D move, W jump, J attack, "
               f"K block, R restart, M menu, Esc quit")
        screen.blit(font.render(hud, True, (200, 200, 200)), (16, 12))
        text, color = camera_status_line(cam)
        screen.blit(font.render(text, True, color), (16, config.HEIGHT - 34))

        if banner_t > 0 and match.phase is Phase.FIGHT:
            centered(screen, big, banner, 160, (255, 220, 60))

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
            if bracket.over and bracket.champion == "YOU":
                head = "CHAMPION!"
            elif bracket.over:
                head = "ELIMINATED"
            else:
                head = f"YOU ADVANCE to the {bracket.stage.value}"
            centered(screen, big, head, 250, (255, 220, 60))
            y = 310
            for line in bracket.history:
                centered(screen, font, line, y, (220, 220, 220))
                y += 28
            prompt = ("R: new tournament    M: menu" if bracket.over
                      else f"Enter/Space: fight {bracket.opponent_name}")
            centered(screen, font, prompt, y + 14, (180, 220, 255))

        pygame.display.flip()

    if cam is not None:
        cam.stop()
    pygame.quit()


if __name__ == "__main__":
    main()