"""Main menu buttons and screen navigation."""

import sys
from typing import TYPE_CHECKING

import pygame

from ui.screens.gameplay import Gameplay
from ui.screens.highscores import Highscores
from ui.screens.instructions import Instructions
from ui.screens.screen import Screen

if TYPE_CHECKING:
    from ui.app import App


ITEMS = ("START GAME", "HIGHSCORES", "INSTRUCTIONS", "EXIT")
NAVY = (5, 18, 50)
GOLD = (255, 204, 70)
ORANGE = (255, 148, 25)
WHITE = (245, 249, 255)


class Menu(Screen):
    """Use one set of rectangles for drawing, hovering and clicking."""

    def __init__(self, app: "App") -> None:
        super().__init__(app)
        frame = app.screen.get_rect()
        width, height = frame.size
        self.background = pygame.Surface(frame.size)
        self.background.fill(NAVY)
        try:
            arena = app.load_image(f"menu/arena_{app.layout}.png", alpha=False)
            crop = frame.fit(arena.get_rect())
            self.background = pygame.transform.smoothscale(
                arena.subsurface(crop), frame.size
            )
        except (OSError, ValueError, pygame.error) as error:
            print(f"Menu background unavailable: {error}", file=sys.stderr)

        try:
            logo = app.load_image("menu/logo.png")
        except (OSError, ValueError, pygame.error) as error:
            print(f"Menu logo unavailable: {error}", file=sys.stderr)
            logo = pygame.font.Font(None, 90).render(
                "PAC-MAN BASKETBALL", True, GOLD
            )
        area = pygame.Rect(0, 0, round(width * .60), round(height * .28))
        self.logo = pygame.transform.smoothscale(
            logo, logo.get_rect().fit(area).size
        )
        self.logo_rect = self.logo.get_rect(
            midtop=(frame.centerx, round(height * .03))
        )

        self.selected_index = 0
        self.button_rects: list[pygame.Rect] = []
        button_height = round(height * .085)
        button_width = round(min(width * .44, height * .56))
        top = self.logo_rect.bottom + round(height * .06)
        gap = round(height * .025)
        for index in range(len(ITEMS)):
            rect = pygame.Rect(0, 0, button_width, button_height)
            rect.midtop = frame.centerx, top + index * (button_height + gap)
            self.button_rects.append(rect)

        self.font = pygame.font.Font(None, round(button_height * .61))
        self.font.set_italic(True)
        self.background.blit(self.logo, self.logo_rect)

    def _activate(self) -> None:
        """Open the selected screen or exit."""
        manager = self.app.screen_manager
        action = ITEMS[self.selected_index]
        if action == "START GAME":
            manager.push(Gameplay(self.app))
        elif action == "HIGHSCORES":
            manager.push(Highscores(self.app, self.background))
        elif action == "INSTRUCTIONS":
            manager.push(Instructions(self.app, self.logo))
        else:
            self.app.running = False

    def handle_event(self, event: pygame.event.Event) -> None:
        """Share selection and activation between mouse and keyboard."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.app.running = False
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._activate()
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.selected_index = (self.selected_index - 1) % len(ITEMS)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_index = (self.selected_index + 1) % len(ITEMS)
            return

        if event.type not in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            return
        x, y = event.pos
        for index, rect in enumerate(self.button_rects):
            if rect.left <= x < rect.right and rect.top <= y < rect.bottom:
                self.selected_index = index
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._activate()
                return

    def update(self, dt: float) -> None:
        """Selection changes only on input."""

    def _button(self, rect: pygame.Rect, label: str, active: bool) -> None:
        """Draw an outlined arena sign with a bright selection state."""
        screen = self.app.screen
        radius = rect.height // 4
        border = max(2, rect.height // 20)
        pygame.draw.rect(screen, GOLD if active else ORANGE, rect,
                         border_radius=radius)
        inner = rect.inflate(-2 * border, -2 * border)
        pygame.draw.rect(screen, ORANGE if active else NAVY, inner,
                         border_radius=radius - border)
        text = self.font.render(label, True, NAVY if active else WHITE)
        screen.blit(text, text.get_rect(center=rect.center))

    def draw(self) -> None:
        """Draw the main menu and highlight the selected button."""
        self.app.screen.blit(self.background, (0, 0))
        for index, rect in enumerate(self.button_rects):
            self._button(rect, ITEMS[index], index == self.selected_index)
