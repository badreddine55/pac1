
from pathlib import Path

import pygame
import random
from game.maze_adapter import (
    MazeData,
    MazeGenerationError,
    generate_maze,
)
from engine.renderer import MazeRenderer
from engine.player import Player
from game.pathfinding_Ay import reachable_cells, largest_region
from engine.pickups import Pacgum , SuperPacgum
from engine.ghost import Ghost
BASE_DIR = Path(__file__).resolve().parent.parent
ASSET_DIR = BASE_DIR / "assets"

MARGIN = 60



class Field:
    """All objects of one level. x = column, y = row."""

    def __init__(
        self,
        screen: pygame.Surface,
        maze_data: MazeData,
        renderer: MazeRenderer,
    ) -> None:
        self.screen = screen
        self.maze_data = maze_data
        self.renderer = renderer

        self.cell_size = renderer.cell_size
        self.offset_x = renderer.offset_x
        self.offset_y = renderer.offset_y

        self.pgms: dict[tuple[int, int], Pacgum] = {}
        self.super_pgms: dict[tuple[int, int], SuperPacgum] = {}
        self.score = 0
        self.edible_frames = 0      # frames left while ghosts are edible


        # Load each image only once
        size = max(1, int(self.cell_size * 0.9))

        self.pacgum_image = PacManGame.load_image(
            "pacgum.gif",
            size=(size, size),
            alpha=True,
        )

        self.super_pacgum_image = PacManGame.load_image(
            "bright-golden-pacgum.gif",
            size=(size, size),
            alpha=True,
        )
        self.region = largest_region(maze_data)

        self.ghosts: list[Ghost] = []
        self.pgms: list[Pacgum] = []
        self.super_pgms: list[SuperPacgum] = []
        
        self.player = Player(self)

        self.set_ghosts()
        self.set_pgms()
        self.set_super_pgms()

    def corners(self) -> list[tuple[int, int]]:
        """Return the four corners as (x, y)."""
        w = self.maze_data.width
        h = self.maze_data.height

        return [
            (0, 0),
            (w - 1, 0),
            (0, h - 1),
            (w - 1, h - 1),
        ]

    def set_ghosts(self) -> None:
            # """Put one ghost in each corner."""
            # colors = [
            #     (255, 0, 0),      # red
            #     (255, 184, 255),  # pink
            #     (0, 255, 255),    # cyan
            #     (255, 184, 82),   # orange
            # ]
            # self.ghosts = [
            #     Ghost(self, x, y, color)
            #     for (x, y), color in zip(self.corners(), colors)
            # ]
            pass

    def set_pgms(self) -> None:
        """Put a pacgum on every cell of the main region."""
        skip = set(self.corners())
        skip.add(self.player.start)
        self.pgms = {
            (x, y): Pacgum(self, x, y)
            for x, y in sorted(self.region)
            if (x, y) not in skip
        }

    def set_super_pgms(self) -> None:
        """Put a super pacgum in each corner."""
        self.super_pgms = {
            (x, y): SuperPacgum(self, x, y)
            for x, y in self.corners()
        }

    def reset(self) -> None:
        """Recreate ghosts and pacgums."""
        self.set_ghosts()
        self.set_pgms()
        self.set_super_pgms()


    def update(self, config: dict) -> None:
        """Eat pickups when Pac-Man arrives on a cell."""
        if self.edible_frames > 0:
            self.edible_frames -= 1          # edible timer counts down

        cell = self.player.arrived_cell
        if cell is None:
            return

        if cell in self.pgms:
            del self.pgms[cell]
            self.score += config["points_per_pacgum"]

        if cell in self.super_pgms:
            del self.super_pgms[cell]
            self.score += config["points_per_super_pacgum"]
            self.edible_frames = config["ghost_edible_duration"] * 60

    def level_complete(self) -> bool:
        """True when every pacgum has been eaten."""
        return not self.pgms
    


class PacManGame:
    """Window, main loop and level objects."""

    def __init__(self, config: dict) -> None:
        """Create the window. The level is built by load_level()."""
        pygame.init()
        self.config = config
        self.width, self.height = pygame.display.get_desktop_sizes()[0]
        self.screen = pygame.display.set_mode(
            (self.width, self.height),
            pygame.FULLSCREEN,
        )
        pygame.display.set_caption("Pac-Man Basketball")

        self.clock = pygame.time.Clock()
        self.running = True
        self.level_index = 0

        self.background_menu = self.load_image(
            "Midnight Arena Court with Open Center.png",
            size=(self.width, self.height),
            alpha=False,
        )

    def load_level(self, level: int) -> None:
        """Build the maze, renderer and field for the given level."""
        self.level_index = level
        size = self.config["levels"][level]

        # Level 1 uses the fixed seed, the next ones are random
        if level == 0:
            seed = self.config["seed"]
        else:
            seed = random.randrange(2**32)

        try:
            self.maze_data: MazeData = generate_maze(
                size["width"],
                size["height"],
                seed=seed,
            )
        except MazeGenerationError as exc:
            raise SystemExit(f"Maze error: {exc}") from exc

        self.maze = MazeRenderer(
            screen=self.screen,
            maze=self.maze_data,
            margin=MARGIN,
        )
        self.field = Field(self.screen, self.maze_data, self.maze)
    @staticmethod
    def load_image(
        filename: str,
        size: tuple[int, int] | None = None,
        alpha: bool = True,
    ) -> pygame.Surface:
        """Load an image from assets or its subfolders."""

        path = ASSET_DIR / filename

        if not path.is_file():
            matches = list(ASSET_DIR.rglob(filename))

            if not matches:
                raise FileNotFoundError(f"Missing asset: {filename}")

            if len(matches) > 1:
                raise ValueError(f"Multiple assets found: {filename}")

            path = matches[0]

        image = pygame.image.load(str(path))
        image = image.convert_alpha() if alpha else image.convert()

        if size is not None:
            image = pygame.transform.smoothscale(image, size)

        return image

    def handle_events(self) -> None:
        """Handle window and keyboard events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
            self.field.player.handle_event(event)

    def _draw(self) -> None:
        """Draw one frame."""
        self.screen.blit(self.background_menu, (0, 0))

        self.maze.draw()

        for pgm in self.field.pgms.values():
            pgm.draw()
        for s_pgm in self.field.super_pgms.values():
            s_pgm.draw()

        # for ghost in self.field.ghosts:
        #     ghost.draw()

        self.field.player.draw()

        pygame.display.flip()

    def _update(self) -> None:
        """Update the game objects."""
        self.field.player.update()
        # self.field.update(self.config)      # <- NEW

        for ghost in self.field.ghosts:
            ghost.update()

    def run(self) -> None:
        """Main loop at 60 FPS."""
        while self.running:
            self.handle_events()

            if not self.running:
                break

            self._update()
            self._draw()

            self.clock.tick(60)


if __name__ == "__main__":
    try:
        PacManGame().run()

    except (FileNotFoundError, ValueError, pygame.error) as err:
        print(f"Error: {err}")

    finally:
        pygame.quit()
