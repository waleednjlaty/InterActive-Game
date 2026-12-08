import pygame


class Weapon:
    WIDTH = 130
    HEIGHT = 45

    def __init__(self):
        self.x = 640.0
        # Spawn above the character so the weapon cannot collide on frame 1.
        self.y = -400.0
        self.velocity_y = 0.0
        self.gravity = 1800.0
        self.rotation = 0.0
        self.falling = True
        self.visible = True
        self.impacted = False

    def get_rect(self):
        return pygame.Rect(
            round(self.x - self.WIDTH / 2),
            round(self.y - self.HEIGHT / 2),
            self.WIDTH,
            self.HEIGHT,
        )

    def update(self, dt, character):
        """Advance the weapon; return True exactly once when it hits the head."""
        if not self.visible or not self.falling:
            return False

        dt = max(0.0, float(dt))
        previous_bottom = self.y + self.HEIGHT / 2

        self.velocity_y += self.gravity * dt
        self.y += self.velocity_y * dt

        head_rect = character.get_head_hitbox()
        current_bottom = self.y + self.HEIGHT / 2
        horizontal_overlap = (
            self.x + self.WIDTH / 2 > head_rect.left
            and self.x - self.WIDTH / 2 < head_rect.right
        )
        crossed_head_top = (
            previous_bottom <= head_rect.top <= current_bottom
        )

        if horizontal_overlap and crossed_head_top:
            self.y = head_rect.top - self.HEIGHT / 2
            self.velocity_y = 0.0
            self.falling = False
            self.impacted = True
            return True

        return False

    def draw(self, screen):
        if not self.visible:
            return

        weapon_surface = pygame.Surface(
            (self.WIDTH, self.HEIGHT), pygame.SRCALPHA
        )

        # Receiver / body
        pygame.draw.rect(weapon_surface, (35, 35, 35), (15, 13, 75, 12))
        # Magazine
        pygame.draw.polygon(
            weapon_surface,
            (20, 20, 20),
            [(55, 25), (75, 25), (85, 42), (65, 42)],
        )
        # Grip
        pygame.draw.polygon(
            weapon_surface,
            (20, 20, 20),
            [(25, 25), (42, 25), (38, 40), (22, 40)],
        )
        # Barrel
        pygame.draw.rect(weapon_surface, (15, 15, 15), (88, 16, 35, 5))

        rotated = pygame.transform.rotate(weapon_surface, self.rotation)
        rect = rotated.get_rect(center=(round(self.x), round(self.y)))
        screen.blit(rotated, rect)
