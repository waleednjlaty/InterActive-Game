"""A simple stick figure that falls once and stays on the ground."""
import pygame
from .skeleton import Skeleton


class Character:
    def __init__(self, x=640, ground_y=570):
        self.skeleton = Skeleton()
        self.color = (12, 12, 12)
        self.x = float(x)
        self.y = -100.0
        self.ground_y = float(ground_y)
        self.velocity_y = 0.0
        self.gravity = 1800.0
        self.landed = False

    def update(self, dt):
        if self.landed:
            return

        self.velocity_y += self.gravity * dt
        self.y += self.velocity_y * dt

        # The character's feet are 140 px below its local anchor.
        landing_y = self.ground_y - 140
        if self.y >= landing_y:
            self.y = landing_y
            self.velocity_y = 0.0
            self.landed = True

    def draw(self, surface):
        joints = self.skeleton.joints
        offset_x = self.x - 640
        offset_y = self.y - 350

        def point(name):
            x, y = joints[name]
            return (round(x + offset_x), round(y + offset_y))

        def line(start, end, width=5):
            pygame.draw.line(surface, self.color, start, end, width)
            pygame.draw.circle(surface, self.color, start, max(2, width // 2))
            pygame.draw.circle(surface, self.color, end, max(2, width // 2))

        pygame.draw.circle(surface, self.color, point("head"), 20, 4)
        line(point("neck"), point("hip"), 6)
        line(point("neck"), point("left_shoulder"))
        line(point("neck"), point("right_shoulder"))
        line(point("left_shoulder"), point("left_elbow"))
        line(point("left_elbow"), point("left_hand"))
        line(point("right_shoulder"), point("right_elbow"))
        line(point("right_elbow"), point("right_hand"))
        line(point("hip"), point("left_knee"))
        line(point("left_knee"), point("left_foot"))
        line(point("hip"), point("right_knee"))
        line(point("right_knee"), point("right_foot"))
