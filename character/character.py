"""Procedural animated stick-figure character."""
import math
import pygame
from . import states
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
        self.state = states.FALLING
        self.state_time = 0.0
        self.facing = 1
        self.pose_progress = 0.0
        self.blink_time = 0.0

    @property
    def grounded(self):
        return self.state not in (states.FALLING, states.EXITING)

    @property
    def stunned(self):
        return self.state == states.STUNNED

    def change_state(self, new_state):
        if self.state != new_state:
            self.state = new_state
            self.state_time = 0.0
            self.pose_progress = 0.0

    def update(self, dt):
        self.state_time += dt
        if self.state == states.FALLING:
            self.velocity_y += self.gravity * dt
            self.y += self.velocity_y * dt
            if self.y >= self.ground_y - 220:
                self.y = self.ground_y - 220
                self.velocity_y = 0.0
                self.change_state(states.STUNNED)
        elif self.state == states.STUNNED:
            if self.state_time >= 2.2:
                self.change_state(states.PICKING_UP)
        elif self.state == states.PICKING_UP:
            self.pose_progress = min(1.0, self.state_time / 0.85)
            if self.pose_progress >= 1.0:
                self.change_state(states.GUARDING)
        elif self.state == states.CELEBRATING:
            if self.state_time >= 1.4:
                self.change_state(states.GUARDING)
        elif self.state == states.DAMAGED:
            if self.state_time >= 1.8:
                self.change_state(states.EXITING)
        elif self.state == states.EXITING:
            self.x += 260.0 * dt
            if self.x > 1370:
                self.change_state(states.SLEEPING)
        self.blink_time += dt

    def get_hand_position(self, side="right"):
        if self.state in (states.GUARDING, states.PICKING_UP):
            offset = 0 if side == "right" else -28
            return pygame.Vector2(self.x + 25 + offset, self.y - 35)
        joint = self.skeleton.joints["right_hand" if side == "right" else "left_hand"]
        return pygame.Vector2(self.x + joint[0] - 640, self.y + joint[1] - 350)

    def draw(self, surface):
        j = self.skeleton.joints
        ox, oy = self.x, self.y - 350

        def p(name):
            px, py = j[name]
            return (round(ox + (px - 640) * self.facing), round(py + oy))

        def line(a, b, width=5):
            pygame.draw.line(surface, self.color, a, b, width)
            pygame.draw.circle(surface, self.color, a, max(2, width // 2))
            pygame.draw.circle(surface, self.color, b, max(2, width // 2))

        head = p("head")
        if self.state == states.STUNNED:
            head = (head[0], head[1] + round(math.sin(self.state_time * 12) * 3))
        pygame.draw.circle(surface, self.color, head, 20, 4)
        line(p("neck"), p("hip"), 6)
        line(p("neck"), p("left_shoulder"))
        line(p("neck"), p("right_shoulder"))

        if self.state in (states.GUARDING, states.PICKING_UP):
            k = self.pose_progress if self.state == states.PICKING_UP else 1.0
            le = (round(self.x - 25), round(self.y - 85 + 18 * (1-k)))
            re = (round(self.x + 55), round(self.y - 90 + 8 * (1-k)))
            lh = (round(self.x + 10), round(self.y - 55))
            rh = (round(self.x + 48), round(self.y - 52))
            line(p("left_shoulder"), le); line(le, lh)
            line(p("right_shoulder"), re); line(re, rh)
        else:
            line(p("left_shoulder"), p("left_elbow"))
            line(p("left_elbow"), p("left_hand"))
            line(p("right_shoulder"), p("right_elbow"))
            line(p("right_elbow"), p("right_hand"))

        line(p("hip"), p("left_knee")); line(p("left_knee"), p("left_foot"))
        line(p("hip"), p("right_knee")); line(p("right_knee"), p("right_foot"))
