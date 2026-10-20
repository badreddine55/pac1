from pathlib import Path

import pygame

from game.maze_adapter import NORTH, EAST, SOUTH, WEST


BASE_DIR = Path(__file__).resolve().parent.parent
ASSET_DIR = BASE_DIR / "assets" / "backgrounds"


class MazeRenderer:
    def __init__(
        self,
        screen: pygame.Surface,
        cols: int,
        rows: int,
        margin: int = 60,
    ) -> None:
        self.screen = screen

        if cols <= 0 or rows <= 0:
            raise ValueError("Maze dimensions must be positive")

        screen_width, screen_height = screen.get_size()

        self.cell_size = min(
            (screen_width - 2 * margin) // cols,
            (screen_height - 2 * margin) // rows,
        )

        if self.cell_size < 1:
            raise ValueError("Maze is too large for the screen")

        maze_width = cols * self.cell_size
        maze_height = rows * self.cell_size

        self.offset_x = (screen_width - maze_width) // 2
        self.offset_y = (screen_height - maze_height) // 2

        self.wall_width = self.cell_size // 2

        wall_path = ASSET_DIR / "wall_horizontal.png"

        if not wall_path.is_file():
            raise FileNotFoundError(f"Missing asset: {wall_path}")

        wall = pygame.image.load(str(wall_path)).convert_alpha()

        # Prepare both orientations once.
        self.wall_horizontal = pygame.transform.smoothscale(
            wall,
            (self.cell_size, self.wall_width),
        )
        self.wall_vertical = pygame.transform.rotate(
            self.wall_horizontal,
            90,
        )

    def draw_cell_walls(
        self,
        mask: int,
        x: int,
        y: int,
    ) -> None:
        size = self.cell_size
        half_width = self.wall_width // 2

        if mask & NORTH:
            self.screen.blit(
                self.wall_horizontal,
                (x, y - half_width),
            )

        if mask & EAST:
            self.screen.blit(
                self.wall_vertical,
                (x + size - half_width, y),
            )

        if mask & SOUTH:
            self.screen.blit(
                self.wall_horizontal,
                (x, y + size - half_width),
            )

        if mask & WEST:
            self.screen.blit(
                self.wall_vertical,
                (x - half_width, y),
            )

    def draw_maze(self, maze: list[list[int]]) -> None:
        for row, row_masks in enumerate(maze):
            for col, mask in enumerate(row_masks):
                x = self.offset_x + col * self.cell_size
                y = self.offset_y + row * self.cell_size

                self.draw_cell_walls(mask, x, y)