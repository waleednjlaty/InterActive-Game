"""Stylized comic smoke puff; not a physical explosion model."""
import pygame

# تأثير دخان كرتوني مرسوم بدوائر متوسعة، وليس محاكاة انفجار فيزيائي.
class Puff:
    # يخزن مركز الدخان ويبدأ مؤقت مدة التأثير.
    def __init__(self, position):
        self.position = pygame.Vector2(position)
        self.time = 0.0
        self.duration = .9

    # يزيد الزمن المنقضي منذ بدء تأثير الدخان.
    def update(self, dt): self.time += dt

    # يكبر الدخان ويخفف شفافيته تدريجياً ثم يرسمه.
    def draw(self, surface):
        if self.time >= self.duration: return
        progress = self.time/self.duration
        radius = round(8+progress*66)
        alpha = round(180*(1-progress))
        layer = pygame.Surface((radius*2+8,radius*2+8), pygame.SRCALPHA)
        pygame.draw.circle(layer, (95,95,95,alpha), (radius+4,radius+4), radius)
        pygame.draw.circle(layer, (60,60,60,alpha), (radius-5,radius+2), max(2,radius//2))
        surface.blit(layer, (self.position.x-radius-4,self.position.y-radius-4))
