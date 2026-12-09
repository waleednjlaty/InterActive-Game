"""Interactive stick figure scene with an AKM prop and index-finger tracking."""
# لتحويل بيانات صورة SVG الناتجة إلى ملف يمكن لـ Pygame تحميله.
import io
# للتعامل مع مسارات الملفات بشكل صحيح مهما كان مجلد التشغيل.
from pathlib import Path

# OpenCV لفتح الكاميرا وقراءة إطارات الفيديو ومعالجتها.
import cv2
# مكتبة إنشاء نافذة اللعبة والرسم وإدارة الأحداث.
import pygame

from config import settings
from character.character import Character
from environment.background import draw_background
from vision.hand_tracking import HandTracker

try:
    import cairosvg
except ImportError:
    cairosvg = None


# المسار الأساسي للمشروع، حتى نعثر على الأصول نسبةً إلى مكان الملف.
ROOT = Path(__file__).resolve().parent


# تفتح الكاميرا، وتجرب طريقة ويندوز أولاً ثم الطريقة العامة عند الفشل.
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


# تحوّل رسم السلاح SVG إلى صورة Pygame بالحجم المطلوب.
def load_akm_sprite():
    svg_path = ROOT / "character" / "akm.svg"
    if cairosvg is None:
        raise RuntimeError("CairoSVG is required to render the AKM SVG. Install requirements.txt.")
    png_bytes = cairosvg.svg2png(url=str(svg_path), output_width=260, output_height=93)
    original = pygame.image.load(io.BytesIO(png_bytes), "akm.png").convert_alpha()
    return pygame.transform.smoothscale(original, (130, 47))


# كائن مستقل يدير سقوط السلاح واصطدامه وارتداده واستقراره.
class FallingAKM:
    """Drop vertically, hit the head, rebound in a rightward arc, and land horizontally."""

    CHARACTER_REST_DELAY = 3.0
    REBOUND_SPEED_X = 245.0
    REBOUND_SPEED_Y = -390.0
    ARC_GRAVITY = 980.0
    GROUND_FRICTION_DURATION = 0.28
    GROUND_SLIDE_DISTANCE = 18.0

    # يهيئ صورة السلاح وموقعه وسرعته وحالات مراحل الحركة.
    def __init__(self, sprite, character):
        self.sprite = sprite
        self.x = float(character.x)
        self.y = -100.0
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.gravity = 1800.0
        self.rotation = 90.0
        self.hit_head = False
        self.arc_started = False
        self.floor_contact = False
        self.floor_slide_elapsed = 0.0
        self.floor_slide_start_x = 0.0
        self.landed = False
        self.impact_flash = 0.0

    @staticmethod
    # يحوّل التقدم إلى انتقال ناعم يبدأ وينتهي بسرعة منخفضة.
    def _smoothstep(value):
        value = max(0.0, min(1.0, value))
        return value * value * (3.0 - 2.0 * value)

    # يحدّث فيزياء السلاح مرة بكل إطار اعتماداً على زمن الإطار والشخصية.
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
                self.velocity_x = self.REBOUND_SPEED_X
                self.velocity_y = self.REBOUND_SPEED_Y
                self.impact_flash = 0.18
            return

        # Immediately rebound up and to the right after head contact.
        self.velocity_y += self.ARC_GRAVITY * dt
        self.x += self.velocity_x * dt
        self.y += self.velocity_y * dt

        descent = max(0.0, min(1.0, (self.velocity_y + 120.0) / 520.0))
        target_rotation = 90.0 - 72.0 * descent
        self.rotation += (target_rotation - self.rotation) * min(1.0, dt * 5.0)

        rotated = pygame.transform.rotate(self.sprite, self.rotation)
        floor_y = settings.GROUND_Y - rotated.get_height() / 2
        if self.y >= floor_y:
            # Snap to exactly 0 degrees and recalculate the floor position for horizontal width/height.
            self.rotation = 0.0
            horizontal_sprite = pygame.transform.rotate(self.sprite, self.rotation)
            self.y = settings.GROUND_Y - horizontal_sprite.get_height() / 2
            self.velocity_x = 0.0
            self.velocity_y = 0.0
            self.floor_contact = True
            self.floor_slide_start_x = self.x
            self.floor_slide_elapsed = 0.0
            self.impact_flash = 0.16

    # يرسم السلاح بعد تدويره، ويعرض ومضة صغيرة عند الاصطدام.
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


# يقرأ إطار الكاميرا، يجهزه للتتبع، ثم يعرض معاينة مصغرة داخل اللعبة.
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

    return finger


# نقطة تشغيل المشهد: إنشاء العناصر، تشغيل الحلقة، ثم تحرير الموارد.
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
    # حلقة اللعبة الرئيسية وتستمر حتى يطلب المستخدم الخروج.
    while running:
        # الزمن بين الإطارات بالثواني مع حد أعلى لتجنب قفزات الفيزياء الكبيرة.
        dt = min(clock.tick(settings.FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        # تحديث حالة وحركة الشخصية أولاً.
        character.update(dt)
        # تحديث السلاح باستخدام حالة الشخصية وموقع رأسها.
        akm.update(dt, character)
        # لا تبدأ الشخصية الجلوس وحك الرأس إلا بعد استقرار السلاح.
        if akm.landed:
            character.start_sit_scratch()

        # رسم الخلفية والإطار قبل رسم عناصر المشهد.
        draw_background(screen)
        # حصر رسم الشخصية والسلاح داخل مساحة اللعب.
        screen.set_clip(play_area)
        character.draw(screen)
        akm.draw(screen)
        screen.set_clip(None)

        # معالجة وعرض الكاميرا؛ finger حالياً لا يُستخدم للتحكم.
        finger = draw_camera_preview(screen, camera, font, tracker)

        pygame.display.flip()

    if tracker is not None:
        tracker.close()
    if camera is not None:
        camera.release()
    pygame.quit()


if __name__ == "__main__":
    main()
