"""Gameplay screen for the existing maze preview."""

from typing import TYPE_CHECKING

import pygame

from ui.screens.screen import Screen

if TYPE_CHECKING:
    from ui.app import App


class Gameplay(Screen):
    """Display the existing maze until gameplay is connected."""

    def __init__(self, app: "App") -> None:
        """Dim the court once, keeping the wall textures sharp."""
        super().__init__(app)
        self.court = app.background_menu.copy()
        shade = pygame.Surface(self.court.get_size(), pygame.SRCALPHA)
        shade.fill((2, 6, 22, 140))
        maze = app.maze
        half = maze.wall_width // 2
        board = maze.surface.get_rect(
            topleft=(maze.offset_x - half, maze.offset_y - half)
        )
        padding = min(maze.cell_size, 28)
        pygame.draw.rect(shade, (2, 6, 22, 235),
                         board.inflate(padding, padding), border_radius=12)
        self.court.blit(shade, (0, 0))

    def handle_event(self, event: pygame.event.Event) -> None:
        """Return to the menu with Escape."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.screen_manager.pop()

    def update(self, dt: float) -> None:
        """The preview is static."""

    def draw(self) -> None:
        """Display the court and maze walls."""
        self.app.screen.blit(self.court, (0, 0))
        self.app.maze.draw()
