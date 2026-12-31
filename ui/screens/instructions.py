"""Movement controls and game rules."""

import sys
from typing import TYPE_CHECKING

import pygame

from ui.screens.menu_page import MenuPage

if TYPE_CHECKING:
    from ui.app import App

INSTRUCTIONS = [
    ("MOVEMENT", "Use ARROW KEYS or WASD to move Pac-Man."),
    ("PACGUMS", "Collect the small dots to earn points."),
    ("SUPER PACGUMS", "Collect golden power-ups to eat ghosts."),
    ("GHOSTS", "Avoid ghosts unless they are edible."),
    ("LIVES", "You have limited lives. Stay alive!"),
    ("LEVELS", "Collect all Pacgums to finish a level."),
    ("PAUSE", "Pause the game when you need a break."),
]


class Instructions(MenuPage):
    """Display each topic beside its explanation."""

    title = "INSTRUCTIONS"

    def __init__(self, app: "App", logo: pygame.Surface) -> None:
        """Keep the arena lights and court outside the text area."""
        frame = app.screen.get_rect()
        try:
            arena = app.load_image("menu/instructions.png", frame.size, False)
        except (OSError, ValueError, pygame.error) as error:
            print(f"Instructions background unavailable: {error}", file=sys.stderr)
            arena = pygame.Surface(frame.size)
            arena.fill((5, 18, 50))
        center = frame.centerx, round(frame.height * .03)
        arena.blit(logo, logo.get_rect(midtop=center))
        super().__init__(app, arena)

    def _draw_content(self, screen: pygame.Surface, y: int) -> None:
        """Fit both columns between the title and Back button."""
        width, height = screen.get_size()
        gap = round(width * .02)
        row_height = (self.back.top - y - height // 40) // len(INSTRUCTIONS)
        heading_width = max(self.body.size(key)[0] for key, _ in INSTRUCTIONS)
        body_width = max(self.body.size(line)[0] for _, line in INSTRUCTIONS)
        left = (width - heading_width - gap - body_width) // 2
        panel = pygame.Rect(left - gap, y, width - 2 * (left - gap),
                            row_height * len(INSTRUCTIONS))
        pygame.draw.rect(screen, (5, 18, 50), panel, border_radius=12)
        for index, (heading, description) in enumerate(INSTRUCTIONS):
            center_y = y + index * row_height + row_height // 2
            label = self.body.render(heading, True, (255, 204, 70))
            text = self.body.render(description, True, "white")
            screen.blit(label, label.get_rect(midleft=(left, center_y)))
            start = left + heading_width + gap
            screen.blit(text, text.get_rect(midleft=(start, center_y)))
