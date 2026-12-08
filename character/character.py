"""Procedurally animated Xiao Xiao-style stick figure."""
import math

import pygame
import pygame.gfxdraw
from .skeleton import Skeleton


class Character:
    SCALE = 0.48
    HEAD_RADIUS = 22
    COLLAPSE_DURATION = 0.62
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
        self.elapsed = 0.0

        self.upright_landing_y = self.ground_y - (140 * self.SCALE)
        # The head rests on the floor after the body rolls onto its side.
        hip_floor_y = self.ground_y - self.HEAD_RADIUS
        self.lying_y = hip_floor_y - (340 - 350) * self.SCALE

    @staticmethod
    def _smoothstep(value):
        value = max(0.0, min(1.0, value))
        return value * value * (3.0 - 2.0 * value)

    def update(self, dt):
        self.elapsed += dt

        if self.landed:
            return

        if self.collapsing:
            self.collapse_progress = min(
                1.0, self.collapse_progress + dt / self.COLLAPSE_DURATION
            )
            eased = self._smoothstep(self.collapse_progress)
            self.pose_angle = self.COLLAPSE_ANGLE * eased
            self.y = self.upright_landing_y + (
                self.lying_y - self.upright_landing_y
            ) * eased

            if self.collapse_progress >= 1.0:
                self.y = self.lying_y
                self.pose_angle = self.COLLAPSE_ANGLE
                self.landed = True
            return

        # A slight body sway makes the descent feel less mechanical.
        self.pose_angle = math.sin(self.elapsed * 5.2) * 3.5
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

    def _limb_angles(self):
        """Return animated upper/lower limb offsets in degrees."""
        t = self.elapsed
        falling_mix = 0.0
        if self.collapsing:
            falling_mix = self._smoothstep(self.collapse_progress)

        # Arms and legs swing independently while falling.
        swing = math.sin(t * 7.0)
        fall_pose = {
            "left_arm": 17.0 * swing,
            "left_elbow": 18.0 + 9.0 * math.sin(t * 8.0 + 0.5),
            "right_arm": -17.0 * math.sin(t * 7.0 + 0.8),
            "right_elbow": -18.0 - 9.0 * math.sin(t * 8.0 + 1.0),
            "left_leg": -13.0 * math.sin(t * 6.0 + 0.3),
            "left_knee": 9.0 * math.sin(t * 7.0),
            "right_leg": 13.0 * math.sin(t * 6.0 + 0.7),
            "right_knee": -9.0 * math.sin(t * 7.0 + 0.8),
        }

        # Relaxed, slightly bent limbs once the figure is lying down.
        rest_pose = {
            "left_arm": 24.0,
            "left_elbow": 48.0,
            "right_arm": -27.0,
            "right_elbow": -52.0,
            "left_leg": -10.0,
            "left_knee": 18.0,
            "right_leg": 12.0,
            "right_knee": -16.0,
        }

        return {
            key: fall_pose[key] + (rest_pose[key] - fall_pose[key]) * falling_mix
            for key in fall_pose
        }

    def draw(self, surface):
        joints = self.skeleton.joints
        scale = self.SCALE
        body_angle = math.radians(self.pose_angle)
        cos_body = math.cos(body_angle)
        sin_body = math.sin(body_angle)

        pivot_x = self.x
        pivot_y = self.y + (340 - 350) * scale

        def world_point(name):
            source_x, source_y = joints[name]
            dx = (source_x - 640) * scale
            dy = (source_y - 340) * scale
            return (
                pivot_x + dx * cos_body - dy * sin_body,
                pivot_y + dx * sin_body + dy * cos_body,
            )

        def rotate_around(point, pivot, degrees):
            angle = math.radians(degrees)
            dx = point[0] - pivot[0]
            dy = point[1] - pivot[1]
            return (
                pivot[0] + dx * math.cos(angle) - dy * math.sin(angle),
                pivot[1] + dx * math.sin(angle) + dy * math.cos(angle),
            )

        pose = self._limb_angles()

        # Torso and head follow the main body motion.
        head = world_point("head")
        neck = world_point("neck")
        hip = world_point("hip")
        left_shoulder = world_point("left_shoulder")
        right_shoulder = world_point("right_shoulder")

        # Each arm is animated around its own shoulder and elbow.
        left_elbow = rotate_around(
            world_point("left_elbow"), left_shoulder, pose["left_arm"]
        )
        left_hand = rotate_around(
            rotate_around(world_point("left_hand"), left_shoulder, pose["left_arm"]),
            left_elbow,
            pose["left_elbow"],
        )
        right_elbow = rotate_around(
            world_point("right_elbow"), right_shoulder, pose["right_arm"]
        )
        right_hand = rotate_around(
            rotate_around(world_point("right_hand"), right_shoulder, pose["right_arm"]),
            right_elbow,
            pose["right_elbow"],
        )

        # Legs swing independently from the pelvis, with separate knee bends.
        left_knee = rotate_around(
            world_point("left_knee"), hip, pose["left_leg"]
        )
        left_foot = rotate_around(
            rotate_around(world_point("left_foot"), hip, pose["left_leg"]),
            left_knee,
            pose["left_knee"],
        )
        right_knee = rotate_around(
            world_point("right_knee"), hip, pose["right_leg"]
        )
        right_foot = rotate_around(
            rotate_around(world_point("right_foot"), hip, pose["right_leg"]),
            right_knee,
            pose["right_knee"],
        )

        def draw_line(start, end, width):
            """Draw a smooth vector-like stroke with fully rounded caps."""
            start_px = (round(start[0]), round(start[1]))
            end_px = (round(end[0]), round(end[1]))
            radius = max(1, width // 2)

            pygame.draw.line(surface, self.color, start_px, end_px, width)

            # Rounded caps remove the square, cut-off look from line segments.
            pygame.draw.circle(surface, self.color, start_px, radius)
            pygame.draw.circle(surface, self.color, end_px, radius)

            # Antialiased outer edges keep the vector strokes visually smooth.
            pygame.gfxdraw.aacircle(surface, start_px[0], start_px[1], radius, self.color)
            pygame.gfxdraw.aacircle(surface, end_px[0], end_px[1], radius, self.color)

        head_center = (round(head[0]), round(head[1]))
        pygame.gfxdraw.filled_circle(
            surface, head_center[0], head_center[1],
            self.HEAD_RADIUS, self.color
        )
        pygame.gfxdraw.aacircle(
            surface, head_center[0], head_center[1],
            self.HEAD_RADIUS, self.color
        )
        draw_line(neck, hip, 14)
        draw_line(neck, left_shoulder, 12)
        draw_line(neck, right_shoulder, 12)
        draw_line(left_shoulder, left_elbow, 12)
        draw_line(left_elbow, left_hand, 12)
        draw_line(right_shoulder, right_elbow, 12)
        draw_line(right_elbow, right_hand, 12)
        draw_line(hip, left_knee, 14)
        draw_line(left_knee, left_foot, 14)
        draw_line(hip, right_knee, 14)
        draw_line(right_knee, right_foot, 14)
