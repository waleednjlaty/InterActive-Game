"""Cartoon dizziness stars."""
import math
import pygame

# تأثير نجوم كرتونية تدور حول رأس الشخصية عند الدوخة.
class Stars:
    # يهيئ زاوية الدوران وحالة التفعيل ونصف قطر المدار.
    def __init__(self):
        self.angle = 0.0
        self.active = False
        self.radius = 38.0

    # يحدّث زاوية دوران النجوم إذا كان التأثير مفعلاً.
    def update(self, dt):
        if self.active:
            self.angle = (self.angle + 210 * dt) % 360

    # يحسب مواقع ثلاث نجوم ويرسمها حول رأس الشخصية.
    def draw(self, surface, character):
        if not self.active: return
        cx, cy = character.x, character.y - 285
        for index in range(3):
            angle = math.radians(self.angle + index * 120)
            x, y = cx + math.cos(angle)*self.radius, cy + math.sin(angle)*13
            points = []
            for point in range(10):
                radius = 9 if point % 2 == 0 else 4
                a = math.radians(point*36 - 90)
                points.append((round(x+math.cos(a)*radius), round(y+math.sin(a)*radius)))
            pygame.draw.polygon(surface, (255,190,0), points)
            pygame.draw.polygon(surface, (40,35,20), points, 1)
