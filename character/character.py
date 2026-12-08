
import pygame
from .skeleton import Skeleton


class Character:

    def __init__(self):
        self.skeleton = Skeleton()
        self.color = (0, 0, 0)
        self.stunned = False
        self.stun_timer = 0
        self.x = 640
        self.y = -100

        self.velocity_y = 0
        self.gravity = 1800

        self.grounded = False
        self.rotation = 0

    def update(self, dt):
        if not self.grounded:
            self.velocity_y += self.gravity * dt
            self.y += self.velocity_y * dt

            if self.y >= 350:
                self.y = 350
                self.velocity_y = 0
                self.grounded = True
        if self.stunned:
            self.stun_timer += dt

    def draw(self, screen):
        j = self.skeleton.joints

        # نحرك جميع المفاصل مع الشخصية
        offset_y = int(self.y - 350)

        def pos(point):
            return (point[0], point[1] + offset_y)

        pygame.draw.circle(
            screen, self.color, pos(j["head"]), 20, 3
        )

        self.draw_line(screen, pos(j["neck"]), pos(j["hip"]))
        self.draw_line(screen, pos(j["left_shoulder"]), pos(j["left_elbow"]))
        self.draw_line(screen, pos(j["left_elbow"]), pos(j["left_hand"]))

        self.draw_line(screen, pos(j["right_shoulder"]), pos(j["right_elbow"]))
        self.draw_line(screen, pos(j["right_elbow"]), pos(j["right_hand"]))

        self.draw_line(screen, pos(j["neck"]), pos(j["left_shoulder"]))
        self.draw_line(screen, pos(j["neck"]), pos(j["right_shoulder"]))

        self.draw_line(screen, pos(j["hip"]), pos(j["left_knee"]))
        self.draw_line(screen, pos(j["left_knee"]), pos(j["left_foot"]))

        self.draw_line(screen, pos(j["hip"]), pos(j["right_knee"]))
        self.draw_line(screen, pos(j["right_knee"]), pos(j["right_foot"]))

    def draw_line(self, screen, start, end):
        pygame.draw.line(screen, self.color, start, end, 4)
