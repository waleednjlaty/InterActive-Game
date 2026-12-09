import pygame
from config import settings


# يملأ الشاشة بلون الخلفية ثم يرسم إطار مساحة اللعب.
def draw_background(screen):
    screen.fill(settings.BACKGROUND_COLOR)

    pygame.draw.rect(
        screen,
        settings.BORDER_COLOR,
        (
            settings.BORDER_MARGIN,
            settings.BORDER_MARGIN,
            settings.WIDTH - settings.BORDER_MARGIN * 2,
            settings.HEIGHT - settings.BORDER_MARGIN * 2
        ),
        settings.BORDER_WIDTH
    )