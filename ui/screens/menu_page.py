"""Shared layout and navigation for menu information pages."""

from typing import TYPE_CHECKING

import pygame

from ui.screens.screen import Screen

if TYPE_CHECKING:
    from ui.app import App


class MenuPage(Screen):
    """Display a title, lines of text and a Back button."""

    title: str
    lines: list[str]

    def __init__(self, app: "App", background: pygame.Surface) -> None:
        super().__init__(app)
        self.background = background
        width, height = self.background.get_size()
        self.font = pygame.font.Font(None, round(height * .052))
        self.font.set_italic(True)
        self.body = pygame.font.Font(None, round(height * .041))
        self.back = pygame.Rect(0, 0, round(min(width * .44, height * .56)),
                                round(height * .085))
        self.back.midbottom = width // 2, round(height * .93)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Return to the previous screen on Back or a keyboard shortcut."""
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                self.app.screen_manager.pop()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            x, y = event.pos
            if (self.back.left <= x < self.back.right
                    and self.back.top <= y < self.back.bottom):
                self.app.screen_manager.pop()

    def update(self, dt: float) -> None:
        """Information pages are static."""

    def draw(self) -> None:
        """Draw the page over the shared arena artwork."""
        screen = self.app.screen
        screen.blit(self.background, (0, 0))
        center = self.back.centerx
        title = self.font.render(self.title, True, (255, 204, 70))
        top = round(screen.get_height() * .34)
        screen.blit(title, title.get_rect(midtop=(center, top)))
        y = top + title.get_height() + self.body.get_height() // 2
        self._draw_content(screen, y)
        pygame.draw.rect(screen, (255, 148, 25), self.back,
                         border_radius=self.back.height // 4)
        label = self.font.render("BACK", True, (5, 18, 50))
        screen.blit(label, label.get_rect(center=self.back.center))

    def _draw_content(self, screen: pygame.Surface, y: int) -> None:
        """Center the default list of text rows."""
        center = self.back.centerx
        for line in self.lines:
            text = self.body.render(line, True, "white")
            screen.blit(text, text.get_rect(midtop=(center, y)))
            y += self.body.get_linesize()
