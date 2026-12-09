"""Interactive ball controlled by optional hand tracking or mouse input."""
import pygame
from config import settings

# يمثل الكرة التي يمكن تحريكها بالماوس أو ربطها بنقطة اليد.
class Ball:
    # يضبط موقع الكرة وسرعتها ونصف قطرها ولونها.
    def __init__(self):
        self.position = pygame.Vector2(settings.WIDTH*.72, settings.HEIGHT*.60)
        self.velocity = pygame.Vector2(-95, -25)
        self.radius = settings.BALL_RADIUS
        self.held = False
        self.visible = True
        self.color = (245,90,65)
        self.bounces = 0

    def set_from_hand(self, point): self.position.update(point)

    # يطبق الجاذبية والارتداد عن الأرض وحدود مساحة اللعب.
    def update(self, dt):
        if not self.visible or self.held: return
        self.velocity.y += settings.BALL_GRAVITY*dt
        self.position += self.velocity*dt
        floor = settings.GROUND_Y - self.radius
        if self.position.y > floor:
            self.position.y = floor
            self.velocity.y = -abs(self.velocity.y)*.76
            self.bounces += 1
            if abs(self.velocity.y) < 70: self.velocity.y = -210
        left = settings.BORDER_MARGIN+self.radius
        right = settings.WIDTH-settings.BORDER_MARGIN-self.radius
        if self.position.x < left:
            self.position.x = left; self.velocity.x *= -1
        elif self.position.x > right:
            self.position.x = right; self.velocity.x *= -1

    # يرسم ظل الكرة وجسمها ولمعة سطحها.
    def draw(self, surface):
        if not self.visible: return
        c = (round(self.position.x), round(self.position.y))
        pygame.draw.circle(surface, (45,35,35), (c[0]+3,c[1]+4), self.radius)
        pygame.draw.circle(surface, self.color, c, self.radius)
        pygame.draw.circle(surface, (255,205,185), (c[0]-6,c[1]-6), 5)
