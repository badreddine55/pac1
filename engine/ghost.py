"""Ghosts: base class with smooth grid movement."""

import random
from typing import TYPE_CHECKING

import pygame

from game.pathfinding_Ay import can_move, DIRECTIONS, OPPOSITE

if TYPE_CHECKING:
    from engine.game_engine import Field

MOVE_FRAMES = 12   # slower than Pac-Man (7), so he can escape


class Ghost:
    """A ghost on a grid cell (x = col, y = row)."""

    def __init__(
        self,
        master: "Field",
        x: int,
        y: int,
        color: tuple[int, int, int] = (255, 0, 0),
    ) -> None:
        """Place the ghost on its home cell."""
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

    def choose_direction(self) -> int | None:
        """Pick a random open direction, avoiding a U-turn if possible."""
        maze = self.master.maze_data
        options = [
            d for d in DIRECTIONS
            if can_move(maze, self.x, self.y, d)
        ]
        if not options:
            return None
        if self.direction is not None and len(options) > 1:
            back = OPPOSITE[self.direction]
            options = [d for d in options if d != back]
        return random.choice(options)

    def update(self) -> None:
        """Slide to the next cell over MOVE_FRAMES frames."""
        if self.moving:
            self.progress += 1
            if self.progress < MOVE_FRAMES:
                return
            self.moving = False

        direction = self.choose_direction()
        if direction is None:
            return

        self.direction = direction
        dx, dy = DIRECTIONS[direction]
        self.prev_x, self.prev_y = self.x, self.y
        self.x += dx
        self.y += dy
        self.moving = True
        self.progress = 0

    def draw(self) -> None:
        """Draw a colored circle with eyes (sprites come later)."""
        cx, cy = self.renderer.cell_center(self.x, self.y)

        if self.moving:
            px, py = self.renderer.cell_center(self.prev_x, self.prev_y)
            t = self.progress / MOVE_FRAMES
            cx = int(px + (cx - px) * t)
            cy = int(py + (cy - py) * t)

        radius = max(2, int(self.renderer.cell_size * 0.4))
        eye = max(1, radius // 4)
        pygame.draw.circle(self.screen, self.color, (cx, cy), radius)
        for dx in (-radius // 2, radius // 2):
            pygame.draw.circle(
                self.screen, (255, 255, 255), (cx + dx, cy - eye), eye + 1
            )