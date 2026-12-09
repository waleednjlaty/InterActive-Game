"""Main game orchestration."""
import pygame
from config import settings
from character.character import Character
from character import states
from objects.weapon import Weapon
from objects.ball import Ball
from objects.projectile import Projectile
from effects.stars import Stars
from effects.particles import ParticleSystem
from effects.explosion import Puff
from effects.screen_damage import ScreenDamage
from environment.background import draw_background

# مدير المسار الموسع للعبة؛ يجمع الشخصية والكرة والسلاح والتأثيرات.
class Game:
    # يستقبل سطح الرسم وحالة الكاميرا ثم يهيئ عناصر اللعبة.
    def __init__(self,screen,camera_enabled=False):
        self.screen = screen
        self.camera_enabled = camera_enabled
        self.reset()

    # يعيد إنشاء عناصر اللعبة وتصفير المؤقتات والقوائم والحالات.
    def reset(self):
        self.character = Character(640,settings.GROUND_Y)
        self.weapon = Weapon()
        self.ball = Ball()
        self.stars = Stars()
        self.particles = ParticleSystem()
        self.damage = ScreenDamage()
        self.projectiles = []
        self.puff = None
        self.hand_point = None
        self.triggered_face_event = False
        self.font = pygame.font.Font(None,25)
        self.quit_requested = False

    # يترجم ضغطات المفاتيح وأحداث الماوس إلى أوامر داخل اللعبة.
    def handle_event(self,event):
        if event.type == pygame.QUIT: self.quit_requested = True
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: self.quit_requested = True
            elif event.key == pygame.K_r: self.reset()
            elif event.key == pygame.K_SPACE: self.fire_toward(self.ball.position)
            elif event.key == pygame.K_c: self.camera_enabled = not self.camera_enabled
            elif event.key == pygame.K_f: self.trigger_face_reaction()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.character.state == states.GUARDING:
                self.fire_toward(event.pos)
            else:
                self.ball.position.update(event.pos)
                self.ball.held = True
        elif event.type == pygame.MOUSEMOTION and self.ball.held:
            self.ball.position.update(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.ball.held:
                self.ball.held = False
                self.ball.velocity.update(0,0)

    # ينشئ مقذوفاً بصرياً من الشخصية باتجاه نقطة الهدف إذا كانت تحرس.
    def fire_toward(self,target):
        if self.character.state != states.GUARDING: return
        origin = (self.character.x+48,self.character.y-270)
        self.projectiles.append(Projectile(origin,target))

    # يفعّل حدث إصابة الوجه مرة واحدة ويشغل تأثيرات الشاشة والدخان والجسيمات.
    def trigger_face_reaction(self):
        if self.triggered_face_event or self.character.state != states.GUARDING: return
        self.triggered_face_event = True
        self.character.change_state(states.DAMAGED)
        center = (settings.WIDTH//2,settings.HEIGHT//2)
        self.puff = Puff(center)
        self.damage.trigger()
        self.particles.burst(center,34,(80,80,80))

    # يحدّث كل عناصر اللعبة والاصطدامات والمؤثرات في كل إطار.
    def update(self,dt):
        if self.quit_requested: return
        self.character.update(dt)
        self.weapon.update(dt,self.character)

        if self.character.state in (states.PICKING_UP,states.GUARDING) and not self.weapon.held:
            self.weapon.attach_to_character(self.character)
        elif self.weapon.held and self.character.state == states.GUARDING:
            self.weapon.position.update(self.character.x+24,self.character.y-62)

        self.stars.active = self.character.state == states.STUNNED
        self.stars.update(dt)

        if self.camera_enabled and self.hand_point is not None:
            self.ball.position.update(self.hand_point)
            self.ball.held = True
        else:
            self.ball.held = False
            self.ball.update(dt)

        if self.character.state == states.GUARDING and self.ball.visible:
            hand = self.character.get_hand_position()
            if self.ball.position.distance_to(hand) < self.ball.radius+23:
                self.ball.velocity.update(0,-280)
                self.character.change_state(states.CELEBRATING)
                self.particles.burst(hand,18)

        for item in self.projectiles: item.update(dt)
        self.projectiles = [item for item in self.projectiles if item.life>0]
        self.particles.update(dt)
        self.damage.update(dt)
        if self.puff:
            self.puff.update(dt)
            if self.puff.time >= self.puff.duration: self.puff = None

    # يرسم الخلفية وجميع العناصر والتأثيرات ثم يعرض الإطار.
    def draw(self):
        draw_background(self.screen)
        pygame.draw.line(self.screen,(35,35,35),
            (settings.BORDER_MARGIN,settings.GROUND_Y),
            (settings.WIDTH-settings.BORDER_MARGIN,settings.GROUND_Y),3)
        self.character.draw(self.screen)
        self.weapon.draw(self.screen)
        self.ball.draw(self.screen)
        self.stars.draw(self.screen,self.character)
        for item in self.projectiles: item.draw(self.screen)
        self.particles.draw(self.screen)
        if self.puff: self.puff.draw(self.screen)
        self.damage.draw(self.screen)

        labels = [
            "Interactive 2D | ESC: quit | R: restart",
            "C: camera toggle | F: face-event demo | SPACE/click: visual streak",
            "State: "+self.character.state.upper()
        ]
        for i,label in enumerate(labels):
            self.screen.blit(self.font.render(label,True,(25,25,25)),(70,65+i*25))
        pygame.display.flip()
