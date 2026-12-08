
import pygame

from config import settings
from environment.background import draw_background
from character.character import Character
from objects.weapon import Weapon
from effects.stars import Stars


def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (settings.WIDTH, settings.HEIGHT)
    )

    pygame.display.set_caption("Interactive 2D")

    clock = pygame.time.Clock()

    character = Character()
    weapon = Weapon()
    stars = Stars()

    running = True

    while running:
        dt = min(clock.tick(settings.FPS) / 1000, 0.05)

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Update
        character.update(dt)
        weapon.update(dt, character)

        if not weapon.falling and not stars.active:
            character.stunned = True
            stars.active = True

        stars.update(dt)

        # Draw
        draw_background(screen)
        character.draw(screen)
        weapon.draw(screen)
        stars.draw(screen, character)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
