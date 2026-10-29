import pygame

from .actions import Action

_KEYMAP = {
    Action.LEFT:   (pygame.K_a, pygame.K_LEFT),
    Action.RIGHT:  (pygame.K_d, pygame.K_RIGHT),
    Action.JUMP:   (pygame.K_w, pygame.K_UP, pygame.K_SPACE),
    Action.ATTACK: (pygame.K_j,),
    Action.BLOCK:  (pygame.K_k,),
}


def read_keyboard_actions() -> set:
    pressed = pygame.key.get_pressed()
    return {a for a, keys in _KEYMAP.items() if any(pressed[k] for k in keys)}