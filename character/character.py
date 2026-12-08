import pygame

from config import settings
from .skeleton import Skeleton


class Character:
    def __init__(self, x=None, y=-200):
        self.skeleton = Skeleton()
        self.color = settings.CHARACTER_COLOR
        self.x = float(settings.WIDTH // 2 if x is None else x)
        # y is the world-space position of the skeleton hip.
        self.y = float(y)

        self.velocity_y = 0.0
        self.gravity = 1800.0
        self.grounded = False
        self.stunned = False
        self.stun_timer = 0.0

        hip_y = self.skeleton.joints["hip"][1]
        foot_y = max(
            self.skeleton.joints["left_foot"][1],
            self.skeleton.joints["right_foot"][1],
        )
        self.ground_y = float(settings.FLOOR_Y - (foot_y - hip_y))

    def update(self, dt):
        dt = max(0.0, float(dt))

        if not self.grounded:
            self.velocity_y += self.gravity * dt
            next_y = self.y + self.velocity_y * dt

            if next_y >= self.ground_y:
                self.y = self.ground_y
                self.velocity_y = 0.0
                self.grounded = True
            else:
                self.y = next_y

        if self.stunned:
            self.stun_timer += dt

    def stun(self):
        """Enter the stunned state once, preserving the original timer."""
        if not self.stunned:
            self.stunned = True
            self.stun_timer = 0.0

    def get_head_hitbox(self):
        head_x, head_y = self.skeleton.joints["head"]
        radius = 20
        hip_y = self.skeleton.joints["hip"][1]
        return pygame.Rect(
            round(self.x + head_x - self.skeleton.joints["hip"][0] - radius),
            round(self.y + head_y - hip_y - radius),
            radius * 2,
            radius * 2,
        )

    def draw(self, screen):
        joints = self.skeleton.joints
        hip_x, hip_y = joints["hip"]
        offset_x = int(self.x - hip_x)
        offset_y = int(self.y - hip_y)

        def pos(point):
            return (point[0] + offset_x, point[1] + offset_y)

        pygame.draw.circle(screen, self.color, pos(joints["head"]), 20, 3)

        segments = (
            ("neck", "hip"),
            ("left_shoulder", "left_elbow"),
            ("left_elbow", "left_hand"),
            ("right_shoulder", "right_elbow"),
            ("right_elbow", "right_hand"),
            ("neck", "left_shoulder"),
            ("neck", "right_shoulder"),
            ("hip", "left_knee"),
            ("left_knee", "left_foot"),
            ("hip", "right_knee"),
            ("right_knee", "right_foot"),
        )
        for start, end in segments:
            pygame.draw.line(
                screen, self.color, pos(joints[start]), pos(joints[end]), 4
            )
