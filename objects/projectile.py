"""Harmless visual light streaks used as a toy game effect."""
import pygame

# يمثل أثراً بصرياً يتحرك من نقطة البداية باتجاه الهدف.
class Projectile:
    # يحسب اتجاه الهدف ويحدد سرعة المقذوف وعمره.
    def __init__(self, start, target):
        self.position = pygame.Vector2(start)
        direction = pygame.Vector2(target) - self.position
        if direction.length_squared() == 0: direction.update(1,0)
        self.velocity = direction.normalize()*760
        self.life = .45

    # يحدّث موضع المقذوف ويقلل عمره المتبقي.
    def update(self, dt):
        self.position += self.velocity*dt
        self.life -= dt

    # يرسم خطاً قصيراً ولمعة لتمثيل حركة المقذوف.
    def draw(self, surface):
        if self.life <= 0: return
        end = self.position - self.velocity.normalize()*18
        pygame.draw.line(surface, (255,220,100), self.position, end, 3)
        pygame.draw.circle(surface, (255,245,190), self.position, 3)
