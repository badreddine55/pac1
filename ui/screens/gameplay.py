"""Gameplay screen for the existing maze preview."""

import pygame

from ui.screens.screen import Screen


class Gameplay(Screen):
    """Display the existing maze until gameplay is connected."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """Return to the menu with Escape."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.screen_manager.pop()

    def update(self, dt: float) -> None:
        """The preview is static."""

    def draw(self) -> None:
        """Display the court and maze walls."""
        self.app.screen.blit(self.app.background_menu, (0, 0))
        self.app.maze.draw()
