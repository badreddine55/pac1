"""Draw textured walls from an engine maze."""

from pathlib import Path

import pygame

from engine.geometry import Direction, Position
from engine.maze import Maze

BACKGROUNDS = Path(__file__).resolve().parents[2] / "assets" / "backgrounds"


class MazeRenderer:
    """Cache the wall layer and map grid cells to screen coordinates."""

    def __init__(
        self, screen: pygame.Surface, maze: Maze, margin: int = 60
    ) -> None:
        self.screen = screen
        self.maze = maze
        width, height = screen.get_size()
        self.cell_size = min(
            (width - 2 * margin) // maze.width,
            (height - 2 * margin) // maze.height,
        )
        if self.cell_size < 1:
            raise ValueError("Maze is too large for the screen")

        self.offset_x = (width - maze.width * self.cell_size) // 2
        self.offset_y = (height - maze.height * self.cell_size) // 2
        self.wall_width = max(2, self.cell_size // 2)
        path = BACKGROUNDS / "wall_horizontal.png"
        wall = pygame.image.load(path).convert_alpha()
        bounds = wall.get_bounding_rect()
        if not bounds:
            raise ValueError("Wall texture is fully transparent")
        self.wall_horizontal = pygame.transform.smoothscale(
            wall.subsurface(bounds), (self.cell_size, self.wall_width)
        )
        # Lift the blue highlights without changing the texture's opacity.
        self.wall_horizontal.fill((24, 82, 102), special_flags=pygame.BLEND_RGB_ADD)
        self.wall_vertical = pygame.transform.rotate(self.wall_horizontal, 90)
        self.surface = self._build_surface()

    def _build_surface(self) -> pygame.Surface:
        """Pad the surface so outer walls can straddle the grid edges."""
        size = self.cell_size
        half = self.wall_width // 2
        surface = pygame.Surface(
            (self.maze.width * size + self.wall_width,
             self.maze.height * size + self.wall_width),
            pygame.SRCALPHA,
        )
        for row in range(self.maze.height):
            for col in range(self.maze.width):
                pos = Position(col, row)
                x = col * size
                y = row * size
                if self.maze.has_wall(pos, Direction.UP):
                    surface.blit(self.wall_horizontal, (x + half, y))
                if self.maze.has_wall(pos, Direction.DOWN):
                    surface.blit(self.wall_horizontal, (x + half, y + size))
                if self.maze.has_wall(pos, Direction.LEFT):
                    surface.blit(self.wall_vertical, (x, y + half))
                if self.maze.has_wall(pos, Direction.RIGHT):
                    surface.blit(self.wall_vertical, (x + size, y + half))
        return surface

    def cell_center(self, col: int, row: int) -> tuple[int, int]:
        """Return the center of a cell in screen pixels."""
        size = self.cell_size
        return (
            self.offset_x + col * size + size // 2,
            self.offset_y + row * size + size // 2,
        )

    def draw(self) -> None:
        """Place the cached walls over the court."""
        half = self.wall_width // 2
        self.screen.blit(self.surface, (self.offset_x - half, self.offset_y - half))
