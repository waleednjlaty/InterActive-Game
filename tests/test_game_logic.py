"""Headless tests for core game state and physics logic."""

import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
pygame.init()

from character.character import Character
from character import states
from objects.weapon import Weapon
from objects.ball import Ball
from effects.stars import Stars


def test_character_falls_then_stuns():
    character = Character(640, 570)
    for _ in range(240):
        character.update(1/60)
    assert character.state == states.STUNNED
    assert character.y == 350


def test_stun_advances_to_pickup_and_guarding():
    character = Character(640, 570)
    character.change_state(states.STUNNED)
    for _ in range(140):
        character.update(1/60)
    assert character.state == states.PICKING_UP
    for _ in range(60):
        character.update(1/60)
    assert character.state == states.GUARDING


def test_weapon_attaches_and_stays_fixed():
    character = Character(640, 570)
    character.change_state(states.GUARDING)
    weapon = Weapon()
    weapon.attach_to_character(character)
    weapon.update(1/60, character)
    assert weapon.held
    assert abs(weapon.x - (character.x + 24)) < 0.001


def test_ball_bounces_off_floor():
    ball = Ball()
    ball.position.y = 560
    ball.velocity.y = 200
    ball.update(0.05)
    assert ball.velocity.y < 0


def test_stars_only_move_when_active():
    stars = Stars()
    stars.update(1.0)
    assert stars.angle == 0
    stars.active = True
    stars.update(0.5)
    assert stars.angle > 0
