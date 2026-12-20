"""The App owns the window, the clock and the main loop."""

from pathlib import Path

import pygame

from engine.screens.screen import Screen

BASE_DIR = Path(__file__).resolve().parent.parent
ASSET_DIR = BASE_DIR / "assets"


class App:
    """Window, main loop and current screen."""

    def __init__(self, config: dict) -> None:
        """Create the one and only window."""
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
        self.current: Screen | None = None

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