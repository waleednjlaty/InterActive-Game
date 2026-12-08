import math

import pygame


class Stars:
    def __init__(self):
        self.angle = 0.0
        self.active = False
        self.radius = 38

    def update(self, dt):
        if self.active:
            self.angle = (self.angle + 180.0 * max(0.0, dt)) % 360.0

    def draw(self, screen, character):
        if not self.active:
            return

        head_rect = character.get_head_hitbox()
        center_x = head_rect.centerx
        center_y = head_rect.centery

        for i in range(3):
            angle = math.radians(self.angle + i * 120)
            x = center_x + math.cos(angle) * self.radius
            y = center_y + math.sin(angle) * 12
            pygame.draw.circle(
                screen, (255, 190, 0), (round(x), round(y)), 5
            )
