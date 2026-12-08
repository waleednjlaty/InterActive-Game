"""Procedurally animated Xiao Xiao-style stick figure."""
import math

import pygame
import pygame.gfxdraw
from .skeleton import Skeleton


class Character:
    SCALE = 0.48
    HEAD_RADIUS = 22
    COLLAPSE_DURATION = 1.05
    COLLAPSE_ANGLE = 90.0
    REST_HOLD_DURATION = 3.0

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
        self.angular_velocity = 0.0
        self.angular_acceleration = 0.0
        self.elapsed = 0.0
        self.impact_time = 0.0
        self.landed_elapsed = 0.0
        self.sit_started = False
        self.sit_progress = 0.0
        self.scratch_time = 0.0
        self.sit_anchor_y = None

        self.upright_landing_y = self.ground_y - (140 * self.SCALE)
        self.lying_y = self.ground_y - self.HEAD_RADIUS - (340 - 350) * self.SCALE

    @staticmethod
    def _clamp(value):
        return max(0.0, min(1.0, value))

    @classmethod
    def _smoothstep(cls, value):
        value = cls._clamp(value)
        return value * value * (3.0 - 2.0 * value)

    @staticmethod
    def _lerp(start, end, amount):
        return start + (end - start) * amount

    def _body_angle(self):
        """Map positive pose angles to a left-facing (-X) body in screen space."""
        return math.radians(-self.pose_angle)

    def _pose_points(self):
        """Return every rendered joint relative to the Hips pivot."""
        joints = self.skeleton.joints
        scale = self.SCALE
        angle = self._body_angle()
        cosine = math.cos(angle)
        sine = math.sin(angle)

        def world_point(name):
            source_x, source_y = joints[name]
            dx = (source_x - 640) * scale
            dy = (source_y - 340) * scale
            return (
                dx * cosine - dy * sine,
                dx * sine + dy * cosine,
            )

        def rotate_around(point, pivot, degrees):
            rotation = math.radians(degrees)
            dx = point[0] - pivot[0]
            dy = point[1] - pivot[1]
            return (
                pivot[0] + dx * math.cos(rotation) - dy * math.sin(rotation),
                pivot[1] + dx * math.sin(rotation) + dy * math.cos(rotation),
            )

        pose = self._limb_angles()
        points = {name: world_point(name) for name in joints}
        left_shoulder = points["left_shoulder"]
        right_shoulder = points["right_shoulder"]
        hip = points["hip"]

        points["left_elbow"] = rotate_around(
            points["left_elbow"], left_shoulder, pose["left_arm"]
        )
        points["left_hand"] = rotate_around(
            rotate_around(world_point("left_hand"), left_shoulder, pose["left_arm"]),
            points["left_elbow"], pose["left_elbow"],
        )
        points["right_elbow"] = rotate_around(
            points["right_elbow"], right_shoulder, pose["right_arm"]
        )
        points["right_hand"] = rotate_around(
            rotate_around(world_point("right_hand"), right_shoulder, pose["right_arm"]),
            points["right_elbow"], pose["right_elbow"],
        )

        points["left_knee"] = rotate_around(
            points["left_knee"], hip, pose["left_leg"]
        )
        points["left_foot"] = rotate_around(
            rotate_around(world_point("left_foot"), hip, pose["left_leg"]),
            points["left_knee"], pose["left_knee"],
        )
        points["right_knee"] = rotate_around(
            points["right_knee"], hip, pose["right_leg"]
        )
        points["right_foot"] = rotate_around(
            rotate_around(world_point("right_foot"), hip, pose["right_leg"]),
            points["right_knee"], pose["right_knee"],
        )
        return points

    def _lowest_local_y(self):
        """Lowest rendered extent below Hips, including head and line thickness."""
        points = self._pose_points()
        extents = [
            points["head"][1] + self.HEAD_RADIUS,
            points["neck"][1] + 7,
            points["hip"][1] + 7,
            points["left_shoulder"][1] + 6,
            points["right_shoulder"][1] + 6,
            points["left_elbow"][1] + 6,
            points["left_hand"][1] + 6,
            points["right_elbow"][1] + 6,
            points["right_hand"][1] + 6,
            points["left_knee"][1] + 7,
            points["left_foot"][1] + 7,
            points["right_knee"][1] + 7,
            points["right_foot"][1] + 7,
        ]
        return max(extents)

    def _keep_body_on_floor(self):
        # Keep the actual lowest rendered part exactly on the floor.
        pivot_y = self.ground_y - self._lowest_local_y()
        self.y = pivot_y + (350 - 340) * self.SCALE

    def start_sit_scratch(self):
        """Begin the seated reaction after the rifle has finished landing."""
        if self.landed and not self.sit_started:
            self.sit_started = True
            self.sit_progress = 0.0
            self.scratch_time = 0.0
            self.sit_anchor_y = self.y

    def update(self, dt):
        self.elapsed += dt

        if self.sit_started:
            self.sit_progress = self._clamp(self.sit_progress + dt / 0.85)
            self.scratch_time += dt
            blend = self._smoothstep(self.sit_progress)
            # Rotate the torso in the screen's XY plane only. Keep the hip
            # pivot at its exact landing coordinate throughout the sit-up.
            # Keep the same left-facing (-X) orientation through the sit reaction.
            self.pose_angle = self._lerp(self.COLLAPSE_ANGLE, 90.0, blend)
            self._keep_body_on_floor()
            return

        if self.landed:
            self.landed_elapsed += dt
            self._keep_body_on_floor()
            return

        if self.collapsing:
            # Treat the torso as a falling rigid body. Gravity creates torque;
            # angular damping absorbs energy as the body settles on the floor.
            angle = math.radians(self.pose_angle)
            lever_length = 70.0
            gravity_torque = (self.gravity / lever_length) * math.sin(angle)
            self.angular_acceleration = gravity_torque - 2.8 * self.angular_velocity
            self.angular_velocity += self.angular_acceleration * dt
            self.pose_angle += math.degrees(self.angular_velocity * dt)

            if self.pose_angle >= self.COLLAPSE_ANGLE:
                self.pose_angle = self.COLLAPSE_ANGLE
                self.angular_velocity = max(0.0, self.angular_velocity) * 0.18

            self.collapse_progress = self._clamp(self.pose_angle / self.COLLAPSE_ANGLE)
            self._keep_body_on_floor()

            # A small amount of angular motion remains until the body naturally
            # loses momentum; then freeze the final pose.
            if self.pose_angle >= 88.0 and abs(self.angular_velocity) < 0.22:
                self.pose_angle = self.COLLAPSE_ANGLE
                self.angular_velocity = 0.0
                self.landed = True
                self._keep_body_on_floor()
                self.landed_elapsed = 0.0
            return

        self.pose_angle = (
            math.sin(self.elapsed * 5.2) * 2.0
            + math.sin(self.elapsed * 8.1) * 0.7
        )
        self.velocity_y += self.gravity * dt
        self.y += self.velocity_y * dt

        if self.y >= self.upright_landing_y:
            self.y = self.upright_landing_y
            self.velocity_y = 0.0
            self.collapsing = True
            # Initial angular impulse starts the topple; gravity drives the rest.
            self.angular_velocity = 2.35
            self.impact_time = self.elapsed

    def head_position(self):
        head_x, head_y = self._pose_points()["head"]
        pivot_y = self.y + (340 - 350) * self.SCALE
        return self.x + head_x, pivot_y + head_y

    def _limb_angles(self):
        t = self.elapsed
        p = self.collapse_progress if self.collapsing else 0.0
        # Limb inertia reacts to the torso's angular speed instead of following
        # a timed "sleep pose" animation.
        swing = min(1.0, abs(self.angular_velocity) / 3.0) if self.collapsing else 0.0
        fall = {
            "left_arm": 17.0 * math.sin(t * 7.0),
            "left_elbow": 24.0 + 17.0 * math.sin(t * 8.0 + 0.5),
            "right_arm": -19.0 * math.sin(t * 7.0 + 0.8),
            "right_elbow": -22.0 - 15.0 * math.sin(t * 8.0 + 1.0),
            "left_leg": -16.0 * math.sin(t * 6.0 + 0.3),
            "left_knee": 13.0 * math.sin(t * 7.0),
            "right_leg": 16.0 * math.sin(t * 6.0 + 0.7),
            "right_knee": -13.0 * math.sin(t * 7.0 + 0.8),
        }
        # Tuck the arms toward the torso and draw both legs together as the
        # body settles. Opposite angles mirror the pose on each side.
        impact_pose = {
            "left_arm": -35.0 - 8.0 * swing,
            "left_elbow": -55.0 - 8.0 * swing,
            "right_arm": 35.0 + 8.0 * swing,
            "right_elbow": 55.0 + 8.0 * swing,
            "left_leg": -17.0,
            "left_knee": -7.0,
            "right_leg": 17.0,
            "right_knee": 7.0,
        }

        # Once landed, use fixed joint angles instead of oscillating values.
        if self.sit_started:
            # One hand reaches the crown and makes a small repeated scratching
            # motion; the other arm balances beside the body.
            scratch = math.sin(self.scratch_time * 13.0) * 7.0
            return {
                # Left arm reaches the left side of the head; the right arm
                # braces the seated body. Both legs fold toward screen-left.
                "left_arm": -112.0 + scratch,
                "left_elbow": -28.0 + scratch * 0.55,
                "right_arm": 8.0,
                "right_elbow": 18.0,
                # Extend the legs along the screen X axis in opposite directions.
                # The torso is rotated -90 degrees around Hips, so the left
                # thigh needs a 180-degree local correction while the right
                # thigh keeps a zero-degree correction.
                # Both legs point toward screen-left (-X), matching the
                # torso/head direction; knees remain fully extended.
                "left_leg": 180.0,
                "left_knee": 0.0,
                "right_leg": 180.0,
                "right_knee": 0.0,
            }

        if self.landed:
            return {
                "left_arm": -35.0,
                "left_elbow": -55.0,
                "right_arm": 35.0,
                "right_elbow": 55.0,
                "left_leg": -17.0,
                "left_knee": -7.0,
                "right_leg": 17.0,
                "right_knee": 7.0,
            }

        blend = self._smoothstep(p)
        return {
            key: self._lerp(fall[key], impact_pose[key], blend)
            for key in fall
        }

    def draw(self, surface):
        pivot_y = self.y + (340 - 350) * self.SCALE
        local = self._pose_points()
        points = {
            name: (self.x + point[0], pivot_y + point[1])
            for name, point in local.items()
        }

        def draw_line(start, end, width):
            start_px = (round(start[0]), round(start[1]))
            end_px = (round(end[0]), round(end[1]))
            radius = max(1, width // 2)
            pygame.draw.line(surface, self.color, start_px, end_px, width)
            pygame.draw.circle(surface, self.color, start_px, radius)
            pygame.draw.circle(surface, self.color, end_px, radius)
            pygame.gfxdraw.aacircle(surface, start_px[0], start_px[1], radius, self.color)
            pygame.gfxdraw.aacircle(surface, end_px[0], end_px[1], radius, self.color)

        head_center = (round(points["head"][0]), round(points["head"][1]))
        pygame.gfxdraw.filled_circle(
            surface, head_center[0], head_center[1], self.HEAD_RADIUS, self.color
        )
        pygame.gfxdraw.aacircle(
            surface, head_center[0], head_center[1], self.HEAD_RADIUS, self.color
        )
        if self.sit_started:
            # Profile nose points toward screen-left (-X).
            pygame.draw.line(
                surface, self.color,
                (head_center[0] - self.HEAD_RADIUS + 2, head_center[1] + 1),
                (head_center[0] - self.HEAD_RADIUS - 4, head_center[1] + 3),
                4,
            )

        draw_line(points["neck"], points["hip"], 14)
        draw_line(points["neck"], points["left_shoulder"], 12)
        draw_line(points["neck"], points["right_shoulder"], 12)
        draw_line(points["left_shoulder"], points["left_elbow"], 12)
        draw_line(points["left_elbow"], points["left_hand"], 12)
        draw_line(points["right_shoulder"], points["right_elbow"], 12)
        draw_line(points["right_elbow"], points["right_hand"], 12)
        draw_line(points["hip"], points["left_knee"], 14)
        draw_line(points["left_knee"], points["left_foot"], 14)
        draw_line(points["hip"], points["right_knee"], 14)
        draw_line(points["right_knee"], points["right_foot"], 14)
