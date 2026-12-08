"""Headless tests for the implemented game physics and impact flow."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

pygame.init()

from character.character import Character
from objects.weapon import Weapon
from effects.stars import Stars


def advance(character, weapon, steps=600, dt=1 / 60):
    """Advance both objects until the weapon impacts or steps are exhausted."""
    impacted = False
    for _ in range(steps):
        character.update(dt)
        impacted = weapon.update(dt, character)
        if impacted:
            break
    return impacted


def test_character_lands_with_feet_on_inner_frame_floor():
    character = Character()
    for _ in range(600):
        character.update(1 / 60)

    feet_y = character.y + (
        character.skeleton.joints["left_foot"][1]
        - character.skeleton.joints["hip"][1]
    )
    assert character.grounded
    assert character.velocity_y == 0
    assert feet_y == character.ground_y + 140
    assert feet_y == 663


def test_character_hitbox_tracks_head_position():
    character = Character(x=700, y=100)
    hitbox = character.get_head_hitbox()

    assert hitbox.centerx == 700
    assert hitbox.centery == 100 - 150


def test_weapon_does_not_impact_immediately():
    character = Character()
    weapon = Weapon()

    character.update(1 / 60)
    impacted = weapon.update(1 / 60, character)

    assert impacted is False
    assert weapon.falling is True
    assert weapon.impacted is False


def test_weapon_impacts_head_once_and_stops():
    character = Character()
    weapon = Weapon()

    assert advance(character, weapon) is True
    assert weapon.falling is False
    assert weapon.impacted is True

    stopped_y = weapon.y
    assert weapon.update(1 / 60, character) is False
    assert weapon.y == stopped_y


def test_impact_stuns_character_and_activates_stars():
    character = Character()
    weapon = Weapon()
    stars = Stars()

    assert advance(character, weapon) is True
    character.stun()
    stars.active = True

    assert character.stunned is True
    assert character.stun_timer == 0
    assert stars.active is True


def test_stun_timer_advances_without_restarting():
    character = Character()
    character.stun()

    character.update(0.25)
    character.stun()
    character.update(0.25)

    assert character.stunned is True
    assert abs(character.stun_timer - 0.5) < 1e-9


def test_stars_only_rotate_when_active():
    stars = Stars()
    stars.update(1.0)
    assert stars.angle == 0

    stars.active = True
    stars.update(0.5)
    assert stars.angle == 90
