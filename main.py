"""Interactive 2D entry point."""
import pygame
import cv2
from config import settings
from engine.game import Game
from vision.camera import Camera
from vision.hand_tracking import HandTracker
from vision.face_tracking import FaceTracker
from interaction.interaction import Interaction

def main():
    pygame.init()
    screen = pygame.display.set_mode((settings.WIDTH,settings.HEIGHT))
    pygame.display.set_caption(settings.TITLE)
    clock = pygame.time.Clock()
    game = Game(screen,settings.VISION_ENABLED_BY_DEFAULT)
    camera = hand_tracker = face_tracker = None
    interaction = Interaction()
    running = True

    while running and not game.quit_requested:
        dt = min(clock.tick(settings.FPS)/1000.0,.05)
        for event in pygame.event.get(): game.handle_event(event)

        if game.camera_enabled and camera is None:
            try:
                camera = Camera(settings.CAMERA_INDEX,settings.CAMERA_WIDTH,
                                settings.CAMERA_HEIGHT,settings.CAMERA_MIRROR)
                if camera.available:
                    hand_tracker,face_tracker = HandTracker(),FaceTracker()
                else:
                    print("Camera unavailable; using mouse/keyboard controls.")
                    game.camera_enabled = False
            except (RuntimeError,ImportError) as error:
                print(f"Vision unavailable: {error}")
                game.camera_enabled = False

        if game.camera_enabled and camera and camera.available:
            frame = camera.read()
            if frame is not None:
                rgb = cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
                hand = hand_tracker.process(rgb) if hand_tracker else None
                face = face_tracker.process(rgb) if face_tracker else None
                game.hand_point = interaction.update_hand(hand,settings.WIDTH,settings.HEIGHT,game.ball)
                if interaction.update_face(face):
                    game.trigger_face_reaction()
                preview = cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
                preview_surface = pygame.image.frombuffer(
                    preview.tobytes(),(preview.shape[1],preview.shape[0]),"RGB")
                preview_surface = pygame.transform.smoothscale(preview_surface,(240,180))
                screen.blit(preview_surface,(settings.WIDTH-270,70))

        game.update(dt)
        game.draw()
        running = not game.quit_requested

    if hand_tracker: hand_tracker.close()
    if face_tracker: face_tracker.close()
    if camera: camera.release()
    pygame.quit()

if __name__ == "__main__":
    main()
