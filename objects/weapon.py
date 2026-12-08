
import pygame
import math


class Weapon:

    def __init__(self):
        self.x = 640
        self.y = -100

        self.velocity_y = 0
        self.gravity = 1800

        self.rotation = 0
        self.falling = True
        self.visible = True

    def update(self, dt, character):
        if not self.visible:
            return

        if self.falling:
            self.velocity_y += self.gravity * dt
            self.y += self.velocity_y * dt

            if self.y >= character.y - 85:
                self.y = character.y - 85
                self.velocity_y = -180
                self.falling = False

    def draw(self, screen):
        if not self.visible:
            return

        weapon_surface = pygame.Surface((130, 45), pygame.SRCALPHA)

        # جسم السلاح
        pygame.draw.rect(weapon_surface, (35, 35, 35), (15, 13, 75, 12))

        # المخزن
        pygame.draw.polygon(
            weapon_surface,
            (20, 20, 20),
            [(55, 25), (75, 25), (85, 42), (65, 42)]
        )

        # المقبض
        pygame.draw.polygon(
            weapon_surface,
            (20, 20, 20),
            [(25, 25), (42, 25), (38, 40), (22, 40)]
        )

        # السبطانة
        pygame.draw.rect(weapon_surface, (15, 15, 15), (88, 16, 35, 5))

        rotated = pygame.transform.rotate(weapon_surface, self.rotation)

        rect = rotated.get_rect(center=(self.x, self.y))
        screen.blit(rotated, rect)
