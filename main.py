"""Interactive stick figure scene with an AKM prop and index-finger tracking."""
import io
from pathlib import Path

import cv2
import pygame

from config import settings
from character.character import Character
from environment.background import draw_background
from vision.hand_tracking import HandTracker

try:
    import cairosvg
except ImportError:
    cairosvg = None


ROOT = Path(__file__).resolve().parent


def open_camera():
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


def load_akm_sprite():
    svg_path = ROOT / "character" / "akm.svg"
    if cairosvg is None:
        raise RuntimeError("CairoSVG is required to render the AKM SVG. Install requirements.txt.")
    png_bytes = cairosvg.svg2png(url=str(svg_path), output_width=260, output_height=93)
    original = pygame.image.load(io.BytesIO(png_bytes), "akm.png").convert_alpha()
    return pygame.transform.smoothscale(original, (130, 47))


class FallingAKM:
    """Drop vertically, hit the head, rebound in a rightward arc, and land."""

    CHARACTER_REST_DELAY = 3.0
    HIT_PAUSE = 0.12
    REBOUND_SPEED_X = 245.0
    REBOUND_SPEED_Y = -390.0
    ARC_GRAVITY = 980.0
    GROUND_FRICTION_DURATION = 0.28
    GROUND_SLIDE_DISTANCE = 18.0

    def __init__(self, sprite, character):
        self.sprite = sprite
        self.x = float(character.x)
        self.y = -100.0
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.gravity = 1800.0
        self.rotation = 90.0
        self.hit_head = False
        self.hit_pause = 0.0
        self.arc_started = False
        self.floor_contact = False
        self.floor_slide_elapsed = 0.0
        self.floor_slide_start_x = 0.0
        self.landed = False
        self.impact_flash = 0.0

    @staticmethod
    def _smoothstep(value):
        value = max(0.0, min(1.0, value))
        return value * value * (3.0 - 2.0 * value)

    def update(self, dt, character):
        self.impact_flash = max(0.0, self.impact_flash - dt)
        if self.landed or not character.landed:
            return

        # The character remains still for three seconds before the rifle starts falling.
        if character.landed_elapsed < self.CHARACTER_REST_DELAY:
            return

        if self.floor_contact:
            self.floor_slide_elapsed = min(
                self.GROUND_FRICTION_DURATION,
                self.floor_slide_elapsed + dt,
            )
            progress = self._smoothstep(
                self.floor_slide_elapsed / self.GROUND_FRICTION_DURATION
            )
            self.x = self.floor_slide_start_x + self.GROUND_SLIDE_DISTANCE * progress
            if self.floor_slide_elapsed >= self.GROUND_FRICTION_DURATION:
                self.landed = True
            return

        if not self.hit_head:
            self.velocity_y += self.gravity * dt
            self.y += self.velocity_y * dt
            head_x, head_y = character.head_position()
            self.x = head_x

            vertical_sprite = pygame.transform.rotate(self.sprite, 90.0)
            head_top = head_y - character.HEAD_RADIUS
            contact_y = head_top - vertical_sprite.get_height() / 2 + 2

            if self.y >= contact_y:
                self.y = contact_y
                self.hit_head = True
                self.velocity_y = 0.0
                self.hit_pause = 0.0
                self.impact_flash = 0.18
            return

        # A tiny impact beat, then launch the rifle up and to the right.
        if not self.arc_started:
            self.hit_pause += dt
            if self.hit_pause >= self.HIT_PAUSE:
                self.arc_started = True
                self.velocity_x = self.REBOUND_SPEED_X
                self.velocity_y = self.REBOUND_SPEED_Y
            return

        self.velocity_y += self.ARC_GRAVITY * dt
        self.x += self.velocity_x * dt
        self.y += self.velocity_y * dt

        # Rotate smoothly as it follows the arc: vertical at impact, tilted on descent.
        horizontal_speed = max(0.0, min(1.0, self.velocity_x / self.REBOUND_SPEED_X))
        descent = max(0.0, min(1.0, (self.velocity_y + 120.0) / 520.0))
        target_rotation = 90.0 - 72.0 * descent
        self.rotation += (target_rotation - self.rotation) * min(1.0, dt * 5.0)

        rotated = pygame.transform.rotate(self.sprite, self.rotation)
        floor_y = settings.GROUND_Y - rotated.get_height() / 2
        if self.y >= floor_y:
            self.y = floor_y
            self.velocity_x = 0.0
            self.velocity_y = 0.0
            self.floor_contact = True
            self.floor_slide_start_x = self.x
            self.floor_slide_elapsed = 0.0
            self.impact_flash = 0.16

    def draw(self, surface):
        rotated = pygame.transform.rotate(self.sprite, self.rotation)
        surface.blit(rotated, rotated.get_rect(center=(round(self.x), round(self.y))))
        if self.impact_flash > 0:
            radius = int(15 * (self.impact_flash / 0.18))
            pygame.draw.circle(
                surface,
                (245, 190, 45),
                (round(self.x), round(self.y + 18)),
                max(2, radius),
                3,
            )


def draw_camera_preview(screen, camera, font, tracker):
    if camera is None:
        screen.blit(font.render("Camera not available", True, (25, 25, 25)), (settings.WIDTH - 250, 70))
        return None

    ok, frame = camera.read()
    if not ok:
        screen.blit(font.render("Camera feed unavailable", True, (25, 25, 25)), (settings.WIDTH - 270, 70))
        return None

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    finger = tracker.process(rgb) if tracker is not None else None
    preview = cv2.resize(rgb, (260, 195), interpolation=cv2.INTER_AREA)
    surface = pygame.image.frombuffer(preview.tobytes(), (260, 195), "RGB")
    x, y = settings.WIDTH - 285, 65
    screen.blit(surface, (x, y))
    pygame.draw.rect(screen, (15, 15, 15), (x, y, 260, 195), 3)

    if finger is not None:
        fx, fy = int(x + finger[0] * 260), int(y + finger[1] * 195)
        pygame.draw.circle(screen, (40, 235, 90), (fx, fy), 8)
        pygame.draw.circle(screen, (255, 255, 255), (fx, fy), 11, 2)
    return finger


def main():
    pygame.init()
    screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT))
    pygame.display.set_caption(settings.TITLE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 25)

    character = Character(x=settings.WIDTH // 2, ground_y=settings.GROUND_Y)
    akm_sprite = load_akm_sprite()
    akm = FallingAKM(akm_sprite, character)

    camera = open_camera()
    tracker = None
    if camera is not None:
        try:
            tracker = HandTracker()
        except RuntimeError as error:
            print(error)
    else:
        print("Could not open a camera. Check Windows camera permissions and CAMERA_INDEX.")

    play_area = pygame.Rect(
        settings.BORDER_MARGIN + settings.BORDER_WIDTH,
        settings.BORDER_MARGIN + settings.BORDER_WIDTH,
        settings.WIDTH - 2 * (settings.BORDER_MARGIN + settings.BORDER_WIDTH),
        settings.GROUND_Y - (settings.BORDER_MARGIN + settings.BORDER_WIDTH),
    )

    running = True
    while running:
        dt = min(clock.tick(settings.FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        character.update(dt)
        akm.update(dt, character)

        draw_background(screen)
        screen.set_clip(play_area)
        character.draw(screen)
        akm.draw(screen)
        screen.set_clip(None)

        finger = draw_camera_preview(screen, camera, font, tracker)

        if finger is not None:
            cursor = (int(finger[0] * settings.WIDTH), int(finger[1] * settings.HEIGHT))
            pygame.draw.circle(screen, (40, 235, 90), cursor, 10, 3)
            label = font.render("Index fingertip", True, (20, 100, 40))
            screen.blit(label, (70, 65))
        else:
            label = font.render("Show your hand to track the index finger", True, (25, 25, 25))
            screen.blit(label, (70, 65))

        pygame.display.flip()

    if tracker is not None:
        tracker.close()
    if camera is not None:
        camera.release()
    pygame.quit()


if __name__ == "__main__":
    main()
