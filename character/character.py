"""A compact, bold stickman; limbs have no separate joint dots."""
import pygame
from .skeleton import Skeleton


class Character:
    SCALE = 0.48
    HEAD_RADIUS = 22

    def __init__(self, x=640, ground_y=670):
        self.skeleton = Skeleton()
        self.color = (0, 0, 0)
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

        # Keep the same landing position as the previous character version.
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

        def line(start, end, width):
            # Draw the limbs only; do not add endpoint/joint circles.
            pygame.draw.line(surface, self.color, start, end, width)

        pygame.draw.circle(surface, self.color, point("head"), self.HEAD_RADIUS)
        line(point("neck"), point("hip"), 14)
        line(point("neck"), point("left_shoulder"), 12)
        line(point("neck"), point("right_shoulder"), 12)
        line(point("left_shoulder"), point("left_elbow"), 12)
        line(point("left_elbow"), point("left_hand"), 12)
        line(point("right_shoulder"), point("right_elbow"), 12)
        line(point("right_elbow"), point("right_hand"), 12)
        line(point("hip"), point("left_knee"), 14)
        line(point("left_knee"), point("left_foot"), 14)
        line(point("hip"), point("right_knee"), 14)
        line(point("right_knee"), point("right_foot"), 14)
