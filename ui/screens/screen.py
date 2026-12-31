"""Base class for the application's screens."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from ui.app import App


class Screen(ABC):
    """Abstract base class for a screen in the application.

    Subclasses must implement event handling, state updates and drawing.

    Attributes:
        app: The application instance that owns this screen.
    """

    def __init__(self, app: "App") -> None:
        """Initialize the screen.

        Args:
            app: The application instance that owns this screen.
        """
        self.app = app

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle a single pygame event.

        Args:
            event: The event to process.
        """

    @abstractmethod
    def update(self, dt: float) -> None:
        """Update the screen's state.

        Args:
            dt: Time elapsed since the previous frame, in seconds.
        """
        pass

    @abstractmethod
    def draw(self) -> None:
        """Draw the screen's contents."""
        pass