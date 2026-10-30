import os

import pygame

from murim import config

STATES = ("idle", "walk", "jump", "attack", "block", "hit", "ko")
FRAME_FPS = 10
SPRITE_SCALE = 1.3  # sprite height relative to the hitbox height


def load_background(path="assets/images/background.png"):
    if not os.path.exists(path):
        return None
    try:
        img = pygame.image.load(path).convert()
        return pygame.transform.smoothscale(img, (config.WIDTH, config.HEIGHT))
    except pygame.error:
        return None


class SpriteSet:
    """Animation strips for one character. Missing files are skipped."""

    def __init__(self, folder):
        self.states = {}
        target_h = int(config.FIGHTER_H * SPRITE_SCALE)
        for name in STATES:
            path = os.path.join(folder, name + ".png")
            if not os.path.exists(path):
                continue
            try:
                sheet = pygame.image.load(path).convert_alpha()
            except pygame.error:
                continue
            h = sheet.get_height()
            count = max(1, sheet.get_width() // h)
            size = (int(h * target_h / h), target_h)
            self.states[name] = [
                pygame.transform.smoothscale(
                    sheet.subsurface((i * h, 0, h, h)), size)
                for i in range(count)
            ]

    @property
    def ok(self):
        return "idle" in self.states


class Animator:
    def __init__(self, sprites):
        self.sprites = sprites
        self.state = "idle"
        self.t = 0.0
        self.last_x = None

    @staticmethod
    def pick(f, moving):
        if f.is_ko:
            return "ko"
        if f.stunned:
            return "hit"
        if f.blocking:
            return "block"
        if f.attack_active:
            return "attack"
        if f.y < config.GROUND_Y - 1:
            return "jump"
        return "walk" if moving else "idle"

    def draw(self, screen, f, dt):
        """Draw the fighter. Returns False if there are no sprites."""
        if not self.sprites.ok:
            return False
        moving = self.last_x is not None and abs(f.x - self.last_x) > 0.1
        self.last_x = f.x
        state = self.pick(f, moving)
        if state not in self.sprites.states:
            state = "idle"
        if state != self.state:
            self.state, self.t = state, 0.0
        else:
            self.t += dt
        frames = self.sprites.states[state]
        i = int(self.t * FRAME_FPS)
        i = min(i, len(frames) - 1) if state == "ko" else i % len(frames)
        img = frames[i]
        if f.facing < 0:
            img = pygame.transform.flip(img, True, False)
        rect = img.get_rect(midbottom=(int(f.x), int(f.y)))
        screen.blit(img, rect)
        if f.blocking and "block" not in self.sprites.states:
            pygame.draw.rect(screen, (80, 160, 255), rect.inflate(12, 12), 3)
        return True