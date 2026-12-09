"""Stylized fictional prop for the character animation."""
import pygame

# سلاح مرسوم برمجياً للمسار الموسع، مستقل عن FallingAKM في main.py.
class Weapon:
    # يهيئ موقع السلاح وسرعته والجاذبية وزاوية الدوران وحالاته.
    def __init__(self, x=640, y=-80):
        self.position = pygame.Vector2(x, y)
        self.velocity = pygame.Vector2()
        self.gravity = 1900.0
        self.rotation = -22.0
        self.angular_velocity = 0.0
        self.falling = True
        self.held = False
        self.visible = True
        self.hit = False

# خاصية تتيح قراءة إحداثي من متجه الموقع مباشرة.
    @property
    def x(self): return self.position.x

# خاصية تتيح قراءة إحداثي من متجه الموقع مباشرة.
    @property
    def y(self): return self.position.y

    # يحرّك السلاح أثناء سقوطه ويتحقق من وصوله إلى مستوى اصطدام الشخصية.
    def update(self, dt, character):
        if not self.visible or self.held: return
        if self.falling:
            self.velocity.y += self.gravity * dt
            self.position += self.velocity * dt
            self.rotation += self.angular_velocity * dt
            impact_y = character.y - 245
            if self.position.y >= impact_y:
                self.position.y = impact_y
                self.velocity.y = 0
                self.angular_velocity = 0
                self.falling = False
                self.hit = True
                character.change_state("stunned")

    # يوقف السقوط ويثبت السلاح بجانب الشخصية عند التقاطه.
    def attach_to_character(self, character):
        self.held = True
        self.falling = False
        self.position.update(character.x + 24, character.y - 62)
        self.rotation = -4

    # يرسم شكل السلاح على سطح شفاف ثم يعرضه بعد تدويره.
    def draw(self, surface):
        if not self.visible: return
        canvas = pygame.Surface((150, 58), pygame.SRCALPHA)
        dark = (32, 32, 32)
        pygame.draw.rect(canvas, dark, (18, 19, 88, 14), border_radius=5)
        pygame.draw.rect(canvas, (65, 65, 65), (95, 23, 39, 6))
        pygame.draw.polygon(canvas, dark, [(58,31),(78,31),(87,53),(68,53)])
        pygame.draw.polygon(canvas, (50,50,50), [(26,31),(46,31),(42,51),(23,46)])
        pygame.draw.circle(canvas, (105,105,105), (32,25), 3)
        rotated = pygame.transform.rotate(canvas, self.rotation)
        surface.blit(rotated, rotated.get_rect(center=(round(self.x), round(self.y))))
