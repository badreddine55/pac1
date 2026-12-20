"""Base class shared by every screen of the game."""

import pygame


class Screen:
    """A screen drawn on the App window (menu, gameplay, pause...)."""

    def __init__(self, app: "App") -> None:  # type: ignore[name-defined]  # noqa: F821
        """Store the app that owns the window."""
        self.app = app

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle one event. Override in a screen."""
        pass

    def update(self) -> None:
        """Update the logic once per frame. Override in a screen."""
        pass

    def draw(self) -> None:
        """Draw the screen. Never call flip() here."""
        pass
