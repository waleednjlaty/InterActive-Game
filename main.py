"""Minimal scene: background, falling stick figure, and live webcam preview."""
import cv2
import pygame

from config import settings
from character.character import Character
from environment.background import draw_background


def open_camera():
    # CAP_DSHOW is preferred on Windows; fall back to the default backend.
    camera = cv2.VideoCapture(settings.CAMERA_INDEX, cv2.CAP_DSHOW)
    if not camera.isOpened():
        camera.release()
        camera = cv2.VideoCapture(settings.CAMERA_INDEX)
    if camera.isOpened():
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, settings.CAMERA_WIDTH)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, settings.CAMERA_HEIGHT)
        return camera
    camera.release()
    return None


def draw_camera_preview(screen, camera, font):
    if camera is None:
        message = font.render("Camera not available", True, (25, 25, 25))
        screen.blit(message, (settings.WIDTH - 250, 70))
        return

    ok, frame = camera.read()
    if not ok:
        message = font.render("Camera feed unavailable", True, (25, 25, 25))
        screen.blit(message, (settings.WIDTH - 270, 70))
        return

    frame = cv2.flip(frame, 1)
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    preview = cv2.resize(frame, (260, 195), interpolation=cv2.INTER_AREA)
    surface = pygame.image.frombuffer(
        preview.tobytes(), (preview.shape[1], preview.shape[0]), "RGB"
    )
    x, y = settings.WIDTH - 285, 65
    screen.blit(surface, (x, y))
    pygame.draw.rect(screen, (15, 15, 15), (x, y, 260, 195), 3)


def main():
    pygame.init()
    screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT))
    pygame.display.set_caption(settings.TITLE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 25)

    character = Character(x=settings.WIDTH // 2, ground_y=settings.GROUND_Y)

    # Camera starts automatically when the program launches.
    camera = open_camera()
    if camera is None:
        print("Could not open a camera. Check Windows camera permissions and CAMERA_INDEX.")

    running = True
    while running:
        dt = min(clock.tick(settings.FPS) / 1000.0, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        character.update(dt)

        draw_background(screen)
        pygame.draw.line(
            screen, (35, 35, 35),
            (settings.BORDER_MARGIN, settings.GROUND_Y),
            (settings.WIDTH - settings.BORDER_MARGIN, settings.GROUND_Y), 3
        )
        character.draw(screen)
        draw_camera_preview(screen, camera, font)

        pygame.display.flip()

    if camera is not None:
        camera.release()
    pygame.quit()


if __name__ == "__main__":
    main()
