
"""Player input, smooth grid movement, and rendering."""

from pathlib import Path
from typing import TYPE_CHECKING

import pygame

from game.maze_adapter import NORTH, EAST, SOUTH, WEST
from game.pathfinding_Ay import can_move, DIRECTIONS

if TYPE_CHECKING:
    from engine.screens.gameplay import Field


BASE_DIR = Path(__file__).resolve().parent.parent
SPRITES_DIR = BASE_DIR / "assets" / "sprites"

KEYS = {
    pygame.K_UP: NORTH,
    pygame.K_w: NORTH,
    pygame.K_RIGHT: EAST,
    pygame.K_d: EAST,
    pygame.K_DOWN: SOUTH,
    pygame.K_s: SOUTH,
    pygame.K_LEFT: WEST,
    pygame.K_a: WEST,
}

# Pac-Man moves one cell every 18 frames.
MOVE_FRAMES = 18


class Player:
    """Draw the player and move it between playable maze cells."""

    def __init__(
        self,
        master: "Field",
        sprite_name: str = "pac-man-chomp.gif",
        scale: float = 0.8,
    ) -> None:
        """Initialize movement state and load the player sprite."""
        self.master = master
        self.screen = master.screen
        self.renderer = master.renderer
        self.scale = scale

        self.direction: int | None = None
        self.wanted: int | None = None

        self.start = self._find_player_start()
        self.col, self.row = self.start
        self.prev_col, self.prev_row = self.start

        self.x, self.y = self.renderer.cell_center(
            self.col, self.row
        )

        self.moving = False
        self.progress = 0
        self.arrived_cell: tuple[int, int] | None = None

        path = SPRITES_DIR / sprite_name

        if not path.is_file():
            raise FileNotFoundError(f"Missing asset: {path}")

        raw = pygame.image.load(str(path)).convert_alpha()

        # Preserve the sprite's aspect ratio.
        max_size = max(1, int(self.renderer.cell_size * scale))
        width, height = raw.get_size()
        ratio = min(max_size / width, max_size / height)

        new_width = max(1, int(width * ratio))
        new_height = max(1, int(height * ratio))

        self.image = pygame.transform.smoothscale(
            raw, (new_width, new_height)
        )

    def _find_player_start(self) -> tuple[int, int]:
        """Return the playable cell closest to the maze center."""
        data = self.master.maze_data
        center_col = data.width // 2
        center_row = data.height // 2

        if not self.master.region:
            raise ValueError("Maze has no playable cells")

        return min(
            self.master.region,
            key=lambda cell: (
                abs(cell[0] - center_col)
                + abs(cell[1] - center_row),
                cell[1],
                cell[0],
            ),
        )

    def update(self) -> None:
        """Advance movement by one frame."""
        self.arrived_cell = None

        if self.moving:
            self.progress += 1

            px, py = self.renderer.cell_center(
                self.prev_col, self.prev_row
            )
            cx, cy = self.renderer.cell_center(
                self.col, self.row
            )

            t = min(1.0, self.progress / MOVE_FRAMES)
            self.x = int(px + (cx - px) * t)
            self.y = int(py + (cy - py) * t)

            if self.progress < MOVE_FRAMES:
                return

            self.moving = False
            self.progress = 0
            self.arrived_cell = (self.col, self.row)

        # Choose the next step only at a cell center.
        maze = self.master.maze_data

        if self.wanted is not None and can_move(
            maze, self.col, self.row, self.wanted
        ):
            self.direction = self.wanted

        if self.direction is not None and can_move(
            maze, self.col, self.row, self.direction
        ):
            dx, dy = DIRECTIONS[self.direction]

            self.prev_col, self.prev_row = self.col, self.row
            self.col += dx
            self.row += dy

            self.moving = True
            self.progress = 0

    def draw(self) -> None:
        """Draw the player at its current pixel position."""
        rect = self.image.get_rect(center=(self.x, self.y))
        self.screen.blit(self.image, rect)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Remember the direction requested using arrows or WASD."""
        if event.type == pygame.KEYDOWN and event.key in KEYS:
            self.wanted = KEYS[event.key]
