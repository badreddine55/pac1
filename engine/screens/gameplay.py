"""The gameplay screen (maze, player, ghosts, pickups)."""

import random

import pygame

from engine.screens.screen import Screen
from game.maze_adapter import MazeData, MazeGenerationError, generate_maze
from engine.renderer import MazeRenderer
from engine.player import Player
from engine.ghost import Ghost
from engine.pickups import Pacgum, SuperPacgum
from game.pathfinding_Ay import largest_region

MARGIN = 60
GOST_IMGES = [
            "red-defender.gif",
            "orange-defender.gif",
            "pink-defender.gif",
            "cyan-defender.gif",
        ]

class Field:
    """All objects of one level. x = column, y = row."""

    def __init__(
        self,
        app,
        maze_data: MazeData,
        renderer: MazeRenderer,
        config: dict,
    ) -> None:
        """Build the level objects."""
        self.app = app
        self.screen = app.screen
        self.maze_data = maze_data
        self.renderer = renderer
        self.config = config

        self.cell_size = renderer.cell_size
        self.offset_x = renderer.offset_x
        self.offset_y = renderer.offset_y

        self.pgms: dict[tuple[int, int], Pacgum] = {}
        self.super_pgms: dict[tuple[int, int], SuperPacgum] = {}
        self.edible_frames = 0
        self.score = 0
        size = max(1, int(self.cell_size * 0.9))
        self.pacgum_image = app.load_image(
            "pacgum.gif", size=(size, size), alpha=True
        )