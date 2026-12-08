"""A compact stickman with a fall-and-collapse landing animation."""
import math

import pygame
from .skeleton import Skeleton


class Character:
    SCALE = 0.48
    HEAD_RADIUS = 22
    COLLAPSE_DURATION = 0.55
    COLLAPSE_ANGLE = 90.0

    def __init__(self, x=640, ground_y=670):
        self.skeleton = Skeleton()
        self.color = (0, 0, 0)
        self.x = float(x)
        self.y = -60.0
        self.ground_y = float(ground_y)
        self.velocity_y = 0.0
        self.gravity = 1800.0
        self.landed = False
        self.collapsing = False
        self.collapse_progress = 0.0
        self.pose_angle = 0.0

        self.upright_landing_y = self.ground_y - (140 * self.SCALE)
        # When lying sideways, place the head's lower edge on the floor.
        hip_floor_y = self.ground_y - self.HEAD_RADIUS
        self.lying_y = hip_floor_y - (340 - 350) * self.SCALE

    def update(self, dt):
        if self.landed:
            return

        if self.collapsing:
            self.collapse_progress = min(
                1.0, self.collapse_progress + dt / self.COLLAPSE_DURATION
            )
            # Smoothly rotate the body and lower it into a lying pose.
            t = self.collapse_progress
            eased = t * t * (3.0 - 2.0 * t)
            self.pose_angle = self.COLLAPSE_ANGLE * eased
            self.y = self.upright_landing_y + (
                self.lying_y - self.upright_landing_y
            ) * eased

            if self.collapse_progress >= 1.0:
                self.y = self.lying_y
                self.pose_angle = self.COLLAPSE_ANGLE
                self.landed = True
            return

        self.velocity_y += self.gravity * dt
        self.y += self.velocity_y * dt

        if self.y >= self.upright_landing_y:
            self.y = self.upright_landing_y
            self.velocity_y = 0.0
            self.collapsing = True

    def head_position(self):
        """Return the current world-space center of the head."""
        angle = math.radians(self.pose_angle)
        dx = 0.0
        dy = (200 - 340) * self.SCALE
        pivot_x = self.x
        pivot_y = self.y + (340 - 350) * self.SCALE
        return (
            pivot_x + dx * math.cos(angle) - dy * math.sin(angle),
            pivot_y + dx * math.sin(angle) + dy * math.cos(angle),
        )

    def draw(self, surface):
        joints = self.skeleton.joints
        scale = self.SCALE
        angle = math.radians(self.pose_angle)
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)

        # Rotate every joint around the pelvis so the whole stickman
        # collapses sideways as one coherent pose.
        pivot_x = self.x
        pivot_y = self.y + (340 - 350) * scale

        def point(name):
            source_x, source_y = joints[name]
            dx = (source_x - 640) * scale
            dy = (source_y - 340) * scale
            rotated_x = dx * cos_a - dy * sin_a
            rotated_y = dx * sin_a + dy * cos_a
            return (
                round(pivot_x + rotated_x),
                round(pivot_y + rotated_y),
            )

        def line(start, end, width):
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
