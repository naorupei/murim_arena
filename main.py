import pygame

from murim import combat, config
from murim.fighter import Fighter
from murim.keyboard_input import read_keyboard_actions
from murim.ai import SimpleAI, DIFFICULTY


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


def main():
    pygame.init()
    screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))
    pygame.display.set_caption("MURIM ARENA - M2")
    font = pygame.font.SysFont(None, 28)
    big = pygame.font.SysFont(None, 72)
    clock = pygame.time.Clock()

    player = Fighter(x=300)
    dummy = Fighter(x=700, facing=-1)
    ai = SimpleAI(dummy, player, **DIFFICULTY["normal"])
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
                player, dummy = Fighter(x=300), Fighter(x=700, facing=-1)
                ai = SimpleAI(dummy, player, **DIFFICULTY["normal"])

        actions = read_keyboard_actions()
        for attacker, result in combat.step_fight(player, dummy, actions, ai.think(dt), dt):
            banner, banner_t = result.upper(), 0.6
        banner_t = max(0.0, banner_t - dt)

        screen.fill((18, 20, 28))
        pygame.draw.line(screen, (90, 80, 70), (0, config.GROUND_Y),
                         (config.WIDTH, config.GROUND_Y), 4)
        draw_fighter(screen, dummy, (40, 80, 170))
        draw_fighter(screen, player, (150, 30, 40))
        draw_health(screen, player, 60, (190, 40, 50))
        draw_health(screen, dummy, config.WIDTH - 460, (60, 110, 200))

        hud = (f"FPS {clock.get_fps():.0f} | A/D move, W jump, J attack, "
               f"K block, R reset, Esc quit")
        screen.blit(font.render(hud, True, (200, 200, 200)), (16, 12))
        if banner_t > 0:
            screen.blit(big.render(banner, True, (255, 220, 60)), (540, 120))
        if dummy.is_ko:
            screen.blit(big.render("KO - press R", True, (255, 80, 80)), (480, 300))
        if player.is_ko:
            screen.blit(big.render("DEFEAT - press R", True, (255, 80, 80)), (440, 300))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()