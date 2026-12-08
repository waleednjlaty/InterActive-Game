
import pygame
import math


class Stars:

    def __init__(self):
        self.angle = 0
        self.active = False
        self.radius = 38

    def update(self, dt):
        if self.active:
            self.angle += 180 * dt

    def draw(self, screen, character):
        if not self.active:
            return

        center_x = character.x
        center_y = character.y - 95

        for i in range(3):
            angle = math.radians(self.angle + i * 120)

            x = center_x + math.cos(angle) * self.radius
            y = center_y + math.sin(angle) * 12

            pygame.draw.circle(
                screen,
                (255, 190, 0),
                (int(x), int(y)),
                5
            )
