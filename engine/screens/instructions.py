"""Instructions screen for Pac-Man Basketball."""

import pygame

from engine.screens.screen import Screen


ORANGE = (255, 150, 20)
NAVY = (10, 18, 50)
WHITE = (255, 255, 255)
YELLOW = (255, 215, 60)
LIGHT_BLUE = (120, 205, 255)

INSTRUCTIONS = [
    (
        "MOVEMENT",
        "Use ARROW KEYS or WASD to move Pac-Man.",
    ),
    (
        "PACGUMS",
        "Collect the small dots to earn points.",
    ),
    (
        "SUPER PACGUMS",
        "Collect golden power-ups to eat ghosts.",
    ),
    (
        "GHOSTS",
        "Avoid ghosts unless they are edible.",
    ),
    (
        "LIVES",
        "You have limited lives. Stay alive!",
    ),
    (
        "LEVELS",
        "Collect all Pacgums to finish a level.",
    ),
    (
        "PAUSE",
        "Pause the game when you need a break.",
    ),
]


class Instructions(Screen):
    """Display game controls and rules."""

    def __init__(self, app) -> None:
        """Prepare the background, instructions, and back button."""
        super().__init__(app)