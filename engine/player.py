
from pathlib import Path
from typing import Any
from game.maze_adapter import NORTH, EAST, SOUTH, WEST
from game.pathfinding_Ay import can_move, DIRECTIONS, reachable_cells
import pygame


BASE_DIR = Path(__file__).resolve().parent.parent
SPRITES_DIR = BASE_DIR / "assets" / "sprites"
KEYS = {
    pygame.K_UP: NORTH,    pygame.K_w: NORTH,
    pygame.K_RIGHT: EAST,  pygame.K_d: EAST,
    pygame.K_DOWN: SOUTH,  pygame.K_s: SOUTH,
    pygame.K_LEFT: WEST,   pygame.K_a: WEST,
}
MOVE_FRAMES = 7   # Pac-Man moves one cell every 7 frames (about 8.5 cells/s at 60 FPS)
class Player:
    """Draws the Pac-Man sprite centered on a grid cell."""

    def __init__(
        self,
        master: Any,
        sprite_name: str = "pac-man-chomp.gif",
        scale: float = 0.8,
    ) -> None:
        self.x = 0
        self.y = 0
        self.screen = master.screen
        self.master = master
        self.renderer = master.renderer
        self.scale = scale
        self.direction: int | None = None   # where Pac-Man moves now
        self.wanted: int | None = None      # last key the player pressed
        self.frame_count = 0

        self.start: tuple[int, int] = self._find_player_start()
        
        self.col, self.row = self.start

        self.prev_col, self.prev_row = self.start   # cell we are leaving
        self.moving = False                          # True while sliding
        self.progress = 0                            # frames spent in this step
        self.arrived_cell: tuple[int, int] | None = None
        path = SPRITES_DIR / sprite_name

        if not path.is_file():
            raise FileNotFoundError(f"Missing asset: {path}")

        raw = pygame.image.load(str(path)).convert_alpha()

        # Scale without changing the image aspect ratio
        max_size = max(1, int(self.renderer.cell_size * scale))

        width, height = raw.get_size()

        ratio = min(
            max_size / width,
            max_size / height,
        )

        new_width = max(1, int(width * ratio))
        new_height = max(1, int(height * ratio))

        self.image = pygame.transform.smoothscale(
            raw,
            (new_width, new_height),
        )


    def _find_player_start(self) -> tuple[int, int]:
        """Return the cell of the main region closest to the center."""
        data = self.master.maze_data
        x, y = data.width // 2, data.height // 2
        return min(
            self.master.region,
            key=lambda c: (abs(c[0] - x) + abs(c[1] - y), c[1], c[0]),
        )
    
    def _check_state(self) -> None:
        """Eat pickups when Pac-Man arrives on a cell."""
        k = None
        for k, v in self.master.pgms.items():
            if (abs(k[0] - int(self.x/100)) < 50 and abs(k[1] - int(self.y/100)) < 50):
                k = k

        if k:      
            self.master.pgms.pop(k)

        # if cell in self.super_pgms:
        #     del self.super_pgms[cell]
        #     self.score += config["points_per_super_pacgum"]
        #     self.edible_frames = config["ghost_edible_duration"] * 60

    def update(self) -> None:
        """Slide to the next cell over MOVE_FRAMES frames."""
        self.arrived_cell = None 
        self.x, self.y = self.renderer.cell_center(self.col, self.row)
        if self.moving:
            #this is the smooth movment
            px, py = self.renderer.cell_center(self.prev_col, self.prev_row)
            t = self.progress / MOVE_FRAMES      # 0.0 -> 1.0
            self.x = int(px + (self.x - px) * t)
            self.y = int(py + (self.y - py) * t)

            self.progress += 1
            if self.progress < MOVE_FRAMES:
                return
            self.moving = False        # arrived at the cell center
            self.arrived_cell = (self.col, self.row)   # just arrived

            self._check_state()
            

        # Here Pac-Man is exactly on a cell: decide the next step
        maze = self.master.maze_data

        if self.wanted and can_move(maze, self.col, self.row, self.wanted):
            self.direction = self.wanted

        if self.direction and can_move(
            maze, self.col, self.row, self.direction
        ):
            dx, dy = DIRECTIONS[self.direction]
            self.prev_col, self.prev_row = self.col, self.row
            self.col += dx
            self.row += dy
            self.moving = True
            self.progress = 0
        
        
            

    def draw(self) -> None:
        """Draw Pac-Man, sliding between two cells while moving."""
        rect = self.image.get_rect(center=(self.x, self.y))
        self.screen.blit(self.image, rect)
    
    def handle_event(self, event: pygame.event.Event) -> None:
        """Store the direction the player asked for."""
        if event.type == pygame.KEYDOWN and event.key in KEYS:
            self.wanted = KEYS[event.key]