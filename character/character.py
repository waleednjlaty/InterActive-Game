"""Smooth silhouette stickman with no visible joint markers."""
import pygame
from .skeleton import Skeleton


class Character:
    SCALE = 0.48
    HEAD_RADIUS = 22
    BODY_WIDTH = 14
    ARM_WIDTH = 12
    LEG_WIDTH = 14
    AA_SCALE = 3

    def __init__(self, x=640, ground_y=663):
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

        # Align the bottom of the feet (including stroke thickness) with the
        # inner/top edge of the frame's bottom border.
        foot_radius = self.LEG_WIDTH / 2
        landing_y = self.ground_y - (140 * self.SCALE) - foot_radius
        if self.y >= landing_y:
            self.y = landing_y
            self.velocity_y = 0.0
            self.landed = True

    def draw(self, surface):
        joints = self.skeleton.joints
        scale = self.SCALE
        aa = self.AA_SCALE
        figure = pygame.Surface((120 * aa, 170 * aa), pygame.SRCALPHA)

        def point(name):
            x, y = joints[name]
            px = 60 + (x - 640) * scale
            py = 85 + (y - 350) * scale
            return (round(px * aa), round(py * aa))

        def path(names, width):
            # One continuous polyline per limb: no separate joint dots.
            pygame.draw.lines(
                figure, self.color, False,
                [point(name) for name in names],
                max(1, round(width * aa))
            )

        pygame.draw.circle(
            figure, self.color, point("head"),
            round(self.HEAD_RADIUS * aa)
        )

        path(["neck", "hip"], self.BODY_WIDTH)
        path(["neck", "left_shoulder", "left_elbow", "left_hand"], self.ARM_WIDTH)
        path(["neck", "right_shoulder", "right_elbow", "right_hand"], self.ARM_WIDTH)
        path(["hip", "left_knee", "left_foot"], self.LEG_WIDTH)
        path(["hip", "right_knee", "right_foot"], self.LEG_WIDTH)

        # Supersampling smooths the silhouette edges when reduced to game size.
        smooth_figure = pygame.transform.smoothscale(figure, (120, 170))
        surface.blit(
            smooth_figure,
            (round(self.x - 60), round(self.y - 85))
        )
