import os

import pygame


class Sounds:
    """Optional sound effects. Missing files or no audio device = silence."""

    def __init__(self, folder="assets/sounds"):
        self.folder = folder
        self.cache = {}
        self.warned = set()
        self.enabled = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.enabled = True
        except pygame.error as exc:
            print(f"[sound] audio disabled: {exc}")

    def play(self, name):
        if not self.enabled:
            return
        name = name.lower().replace(" ", "_")
        if name not in self.cache:
            path = os.path.join(self.folder, name + ".wav")
            sound = None
            if os.path.exists(path):
                try:
                    sound = pygame.mixer.Sound(path)
                except pygame.error as exc:
                    print(f"[sound] cannot load {path}: {exc}")
            elif name not in self.warned:
                self.warned.add(name)
                print(f"[sound] no file for '{name}' (expected {path})")
            self.cache[name] = sound
        sound = self.cache[name]
        if sound is not None:
            sound.play()