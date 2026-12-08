"""A compact classic stickman that falls once and rests on the frame floor."""
import pygame
from .skeleton import Skeleton


class Character:
    SCALE = 0.38

    def __init__(self, x=640, ground_y=670):
        self.skeleton = Skeleton()
        self.color = (12, 12, 12)
        self.x = float(x)
        self.y = -60.0
        self.ground_y = float(ground_y)
        self.velocity_y = 0.0
        self.gravity = 1800.0
        self.landed = False

    def update(self, dt):
        if self.landed:
            return

        self.velocity_y += self.gravity * dt
        self.y += self.velocity_y * dt

        # The lowest foot is 140 source pixels below the anchor.
        landing_y = self.ground_y - (140 * self.SCALE)
        if self.y >= landing_y:
            self.y = landing_y
            self.velocity_y = 0.0
            self.landed = True

    def draw(self, surface):
        joints = self.skeleton.joints
        scale = self.SCALE
        offset_x = self.x - 640
        offset_y = self.y - 350

        def point(name):
            x, y = joints[name]
            return (
                round(640 + (x - 640) * scale + offset_x),
                round(350 + (y - 350) * scale + offset_y),
            )

        def line(start, end, width=2):
            pygame.draw.line(surface, self.color, start, end, width)
            radius = max(1, width // 2)
            pygame.draw.circle(surface, self.color, start, radius)
            pygame.draw.circle(surface, self.color, end, radius)

        pygame.draw.circle(surface, self.color, point("head"), 8, 2)
        line(point("neck"), point("hip"), 3)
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
