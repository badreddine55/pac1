
from pathlib import Path

import pygame

from game.maze_adapter import NORTH, EAST, SOUTH, WEST, MazeData


BASE_DIR = Path(__file__).resolve().parent.parent
ASSET_DIR = BASE_DIR / "assets" / "backgrounds"


class MazeRenderer:
    """Owns cell size and offsets. Draws maze walls using images."""

    def __init__(
        self,
        screen: pygame.Surface,
        maze: MazeData,
        margin: int = 60,
    ) -> None:
        self.screen = screen
        self.maze = maze
        self.cols = maze.width
        self.rows = maze.height

        if self.cols <= 0 or self.rows <= 0:
            raise ValueError("Maze dimensions must be positive")

        screen_width, screen_height = screen.get_size()

        # Calculate the largest square cell that fits the screen
        self.cell_size = min(
            (screen_width - 2 * margin) // self.cols,
            (screen_height - 2 * margin) // self.rows,
        )

        if self.cell_size < 1:
            raise ValueError("Maze is too large for the screen")

        # Calculate maze dimensions
        maze_width = self.cols * self.cell_size
        maze_height = self.rows * self.cell_size

        # Center maze on screen
        self.offset_x = (screen_width - maze_width) // 2
        self.offset_y = (screen_height - maze_height) // 2

        # Thick walls: 50% of cell size
        self.wall_width = max(2, self.cell_size // 2)

        # Load wall image
        wall_path = ASSET_DIR / "wall_horizontal.png"

        if not wall_path.is_file():
            raise FileNotFoundError(f"Missing asset: {wall_path}")

        wall = pygame.image.load(str(wall_path)).convert_alpha()

        # Remove transparent borders
        bounds = wall.get_bounding_rect()

        if bounds.width == 0 or bounds.height == 0:
            raise ValueError("Wall image is fully transparent")

        wall = wall.subsurface(bounds).copy()

        # Each horizontal wall is exactly one cell long
        self.wall_horizontal = pygame.transform.smoothscale(
            wall,
            (self.cell_size, self.wall_width),
        )

        # Rotate horizontal wall to create vertical wall
        self.wall_vertical = pygame.transform.rotate(
            self.wall_horizontal,
            90,
        )

        # Pre-render maze walls
        self.surface = self._build_surface()

    def _build_surface(self) -> pygame.Surface:
        """Draw every maze wall once onto a transparent surface."""

        half = self.wall_width // 2

        surface = pygame.Surface(
            (
                self.cols * self.cell_size + self.wall_width,
                self.rows * self.cell_size + self.wall_width,
            ),
            pygame.SRCALPHA,
        )

        for row, row_masks in enumerate(self.maze.walls):
            for col, mask in enumerate(row_masks):

                x = col * self.cell_size + half
                y = row * self.cell_size + half

                self._draw_cell_walls(surface, mask, x, y)

        return surface

    def _draw_cell_walls(
        self,
        surface: pygame.Surface,
        mask: int,
        x: int,
        y: int,
    ) -> None:
        """Draw wall images centered on cell boundaries."""

        size = self.cell_size
        half = self.wall_width // 2

        if mask & NORTH:
            surface.blit(
                self.wall_horizontal,
                (x, y - half),
            )

        if mask & SOUTH:
            surface.blit(
                self.wall_horizontal,
                (x, y + size - half),
            )

        if mask & WEST:
            surface.blit(
                self.wall_vertical,
                (x - half, y),
            )

        if mask & EAST:
            surface.blit(
                self.wall_vertical,
                (x + size - half, y),
            )

    def cell_center(self, col: int, row: int) -> tuple[int, int]:
        """Return the pixel center of a maze cell."""

        px = (
            self.offset_x
            + col * self.cell_size
            + self.cell_size // 2
        )

        py = (
            self.offset_y
            + row * self.cell_size
            + self.cell_size // 2
        )

        return px, py

    def draw(self) -> None:
        """Draw the pre-rendered maze onto the screen."""

        half = self.wall_width // 2

        self.screen.blit(
            self.surface,
            (
                self.offset_x - half,
                self.offset_y - half,
            ),
        )
