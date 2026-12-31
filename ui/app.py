"""The App owns the window, the clock and the main loop."""

from pathlib import Path

import pygame

from engine.maze import Maze
from ui.renderers.maze_renderer import MazeRenderer
from ui.screens.screen_manager import ScreenManager
from ui.screens.menu import Menu
from engine.maze_loader import generate_maze
from engine.parsing import Parser
BASE_DIR = Path(__file__).resolve().parent.parent
ASSET_DIR = BASE_DIR / "assets" 

class App:
    """Window, main loop and current screen."""

    def __init__(self, config: dict, maze: Maze) -> None:
        pygame.init()
        self.config = config
        self.screen = pygame.display.set_mode(
            pygame.display.get_desktop_sizes()[0],
            pygame.FULLSCREEN,
        )
        # self.screen = pygame.display.set_mode((800, 600))
        self.width, self.height = self.screen.get_size()
        self.layout = self._get_layout()
        pygame.display.set_caption("Pac-Man Basketball")

        self.clock = pygame.time.Clock()
        self.running = True
        self.level_index = 0

        self.background_menu = self.load_image(
            "Midnight Arena Court with Open Center.png",
            size=(self.width, self.height),
            alpha=False,
        )
        self.maze = MazeRenderer(self.screen, maze)
        self.screen_manager = ScreenManager()
        self.screen_manager.push(Menu(self))

    def _get_layout(self) -> str:
        ratio = self.width / self.height

        if ratio >= 1.55:
            return "large"
        return "medium"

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
                break
            self.screen_manager.handle_event(event)

    def _draw(self) -> None:
        """Draw one frame."""
        self.screen_manager.draw()
        pygame.display.flip()

    def update(self, dt: float) -> None:
        self.screen_manager.update(dt)

    def run(self) -> None:
        """Main loop at 60 FPS."""
        while self.running:
            dt = self.clock.tick(60) / 1000

            self.handle_events()

            if not self.running:
                break

            self.update(dt)
            self._draw()

if __name__ == "__main__":
    config = Parser().parse("config.json")

    level = config["levels"][3]

    maze = generate_maze(
        width=level["width"],
        height=level["height"],
        seed=config["seed"],
    )

    app = App(config=config, maze=maze)
    app.run()
