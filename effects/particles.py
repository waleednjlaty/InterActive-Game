"""Particle bursts for cartoon celebrations and smoke."""
import math
import random
import pygame

class Particle:
    def __init__(self, position, color, velocity, life=.7, radius=4):
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2(velocity)
        self.color = color
        self.life = life
        self.max_life = life
        self.radius = radius

    def update(self, dt):
        self.velocity.y += 520*dt
        self.position += self.velocity*dt
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0: return
        radius = max(1, round(self.radius*self.life/self.max_life))
        pygame.draw.circle(surface, self.color, self.position, radius)

class ParticleSystem:
    def __init__(self): self.items = []

    def burst(self, position, count=24, color=(255,190,0)):
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(80,320)
            velocity = (math.cos(angle)*speed, math.sin(angle)*speed)
            self.items.append(Particle(position, color, velocity, random.uniform(.45,.95)))

    def update(self, dt):
        for item in self.items: item.update(dt)
        self.items = [item for item in self.items if item.life > 0]

    def draw(self, surface):
        for item in self.items: item.draw(surface)
