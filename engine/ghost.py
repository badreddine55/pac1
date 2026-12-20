"""Ghosts: base class with smooth grid movement."""

import random
from typing import TYPE_CHECKING

import pygame
from pathlib import Path
from game.pathfinding_Ay import can_move, DIRECTIONS, OPPOSITE

if TYPE_CHECKING:
    from engine.screens.gameplay import Field

MOVE_FRAMES = 12   # slower than Pac-Man (7), so he can escape

BASE_DIR = Path(__file__).resolve().parent.parent
ASSET_DIR = BASE_DIR / "assets"
class Ghost:
    """A ghost on a grid cell (x = col, y = row)."""

    def __init__(
        self,
        master: "Field",
        x: int,
        y: int,
        gost_name: str,
        color: tuple[int, int, int] = (255, 0, 0),
    ) -> None:
        self.screen = master.screen
        self.master = master
        self.renderer = master.renderer
        self.x = x
        self.y = y
        self.home = (x, y)
        self.color = color
        self.direction: int | None = None
        self.prev_x, self.prev_y = x, y
        self.moving = False
        self.progress = 0
        self.gost_name = gost_name

        path = ASSET_DIR / gost_name
        if not path.is_file():
            raise FileNotFoundError(f"Missing asset: {path}")
        gost = pygame.image.load(str(path)).convert_alpha()
        cell = master.renderer.cell_size
        size = max(1, int(cell * 0.9))
        self.image = pygame.transform.smoothscale(gost, (size, size))

    def choose_direction(self) -> int | None:
        """Pick a random open direction, avoiding a U-turn if possible."""
        maze = self.master.maze_data