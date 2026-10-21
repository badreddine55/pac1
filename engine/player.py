from pathlib import Path

import pygame

from engine.renderer import MazeRenderer


BASE_DIR    = Path(__file__).resolve().parent.parent
ASSETS      = BASE_DIR / "assets"
SPRITES_DIR = ASSETS / "sprites"

class PlayerRenderer:
    """Draws the Pac-Man sprite centered on a grid cell."""

    def __init__(
        self,
        screen: pygame.Surface,
        renderer: MazeRenderer,
        sprite_name: str = "pac-man-chomp.gif",
        scale: float = 0.8,
    ) -> None:
        self.screen = screen
        self.renderer = renderer
        self.sprite_name = sprite_name
        self.scale = scale
        path = SPRITES_DIR / sprite_name
        if not path.is_file():
            raise FileNotFoundError(f"Missing asset: {path}")

        raw = pygame.image.load(str(path)).convert_alpha()
        size = max(1, int(self.renderer.cell_size * scale))
        self.sprite = pygame.transform.smoothscale(raw, (size, size))
    def draw(self, position: tuple[int, int]) -> None:
        """Draw Pac-Man at the center of a maze cell."""
        row, col = position

        center_x = (
            self.renderer.offset_x
            + col * self.renderer.cell_size
            + self.renderer.cell_size // 2
        )
        center_y = (
            self.renderer.offset_y
            + row * self.renderer.cell_size
            + self.renderer.cell_size // 2
        )

        rect = self.sprite.get_rect(center=(center_x, center_y))
        self.screen.blit(self.sprite, rect)
        