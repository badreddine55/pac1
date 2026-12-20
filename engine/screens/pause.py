"""Pause screen for Pac-Man Basketball."""

from typing import TYPE_CHECKING

import pygame

from engine.screens.screen import Screen

if TYPE_CHECKING:
    from engine.screens.gameplay import Gameplay


ORANGE = (255, 150, 20)
NAVY = (15, 30, 80)
WHITE = (255, 255, 255)
YELLOW = (255, 215, 60)
LIGHT_BLUE = (160, 210, 255)

LABELS = ["RESUME GAME", "MAIN MENU"]


class Pause(Screen):
    """Display a pause overlay above frozen gameplay."""

    def __init__(
        self,
        app,
        gameplay: "Gameplay",
    ) -> None:
        """Capture gameplay and prepare pause controls."""
        super().__init__(app)

        # Keep the existing gameplay instance.
        # Do not create a new level when resuming.
        self.gameplay = gameplay

        width, height = app.screen.get_size()

        # Capture the last rendered gameplay frame.
        self.background = app.screen.copy()

        # Dark transparent overlay.
        self.overlay = pygame.Surface(
            (width, height),
            pygame.SRCALPHA,
        )
        self.overlay.fill((5, 10, 30, 185))

        # Same responsive 16:9 stage as the menu.
        stage_width = min(
            width,
            int(height * 16 / 9),
        )
        stage_height = int(stage_width * 9 / 16)

        self.stage = pygame.Rect(
            (width - stage_width) // 2,
            (height - stage_height) // 2,
            stage_width,
            stage_height,
        )

        self.unit = max(1.0, stage_height / 100)

        def px(percent: float) -> int:
            """Convert stage width percentage to x."""
            return self.stage.x + int(
                stage_width * percent / 100
            )

        def py(percent: float) -> int:
            """Convert stage height percentage to y."""
            return self.stage.y + int(
                stage_height * percent / 100
            )

        # Fonts.
        self.title_font = pygame.font.Font(
            None,
            max(24, int(9 * self.unit)),
        )

        self.subtitle_font = pygame.font.Font(
            None,
            max(14, int(3.5 * self.unit)),
        )

        self.button_font = pygame.font.Font(
            None,
            max(18, int(5 * self.unit)),
        )

        # Title.
        self.title = self.title_font.render(
            "GAME PAUSED",
            True,
            YELLOW,
        )

        self.title_rect = self.title.get_rect(
            center=(px(50), py(30))
        )

        self.subtitle = self.subtitle_font.render(
            "THE COURT IS WAITING FOR YOU",
            True,
            LIGHT_BLUE,
        )

        self.subtitle_rect = self.subtitle.get_rect(
            center=(px(50), py(38))
        )

        # Central navy panel.
        self.panel_rect = pygame.Rect(
            px(30),
            py(20),
            int(stage_width * 0.40),
            int(stage_height * 0.62),
        )

        self.panel = pygame.Surface(
            self.panel_rect.size,
            pygame.SRCALPHA,
        )

        pygame.draw.rect(
            self.panel,
            (10, 18, 50, 235),
            self.panel.get_rect(),
            border_radius=max(8, int(2 * self.unit)),
        )

        pygame.draw.rect(
            self.panel,
            ORANGE,
            self.panel.get_rect(),
            width=max(2, int(self.unit * 0.35)),
            border_radius=max(8, int(2 * self.unit)),
        )

        # Load the same glossy button used by the menu.
        button_width = int(stage_width * 0.26)

        self.btn_on: pygame.Surface | None = None
        self.btn_off: pygame.Surface | None = None

        try:
            original = app.load_image(
                "Glossy orange arcade menu button.png",
                alpha=True,
            )

            original_width, original_height = (
                original.get_size()
            )

            button_height = max(
                1,
                round(
                    original_height
                    * button_width
                    / original_width
                ),
            )

            self.btn_on = pygame.transform.smoothscale(
                original,
                (button_width, button_height),
            )

            self.btn_off = self.btn_on.copy()
            self.btn_off.fill(
                (150, 150, 150, 255),
                special_flags=pygame.BLEND_RGBA_MULT,
            )

        except (FileNotFoundError, ValueError, pygame.error):
            button_height = int(8 * self.unit)

        # Button positions.
        self.buttons = []

        for center_y in (52, 67):
            rect = pygame.Rect(
                0,
                0,
                button_width,
                button_height,
            )
            rect.center = (px(50), py(center_y))
            self.buttons.append(rect)

        self.selected = 0

        # Pre-render button text.
        self.button_texts = [
            self.button_font.render(
                label,
                True,
                WHITE,
            )
            for label in LABELS
        ]

        self.button_shadows = [
            self.button_font.render(
                label,
                True,
                (0, 0, 0),
            )
            for label in LABELS
        ]

        self.hint = self.subtitle_font.render(
            "ESC / P : RESUME     ENTER : SELECT",
            True,
            LIGHT_BLUE,
        )

        self.hint_rect = self.hint.get_rect(
            center=(px(50), py(88))
        )

    def _resume(self) -> None:
        """Return to the same gameplay instance."""
        self.app.change_screen(self.gameplay)

    def _go_to_menu(self) -> None:
        """Return to the main menu."""
        from engine.screens.menu import Menu

        self.app.change_screen(Menu(self.app))

    def _activate(self, index: int) -> None:
        """Activate a pause menu button."""
        if index == 0:
            self._resume()
        elif index == 1:
            self._go_to_menu()

    def handle_event(
        self,
        event: pygame.event.Event,
    ) -> None:
        """Handle keyboard and mouse navigation."""
        if event.type == pygame.KEYDOWN:
            if event.key in (
                pygame.K_ESCAPE,
                pygame.K_p,
            ):
                self._resume()

            elif event.key in (
                pygame.K_UP,
                pygame.K_w,
            ):
                self.selected = (
                    self.selected - 1
                ) % len(LABELS)

            elif event.key in (
                pygame.K_DOWN,
                pygame.K_s,
            ):
                self.selected = (
                    self.selected + 1
                ) % len(LABELS)

            elif event.key in (
                pygame.K_RETURN,
                pygame.K_KP_ENTER,
            ):
                self._activate(self.selected)

        elif event.type == pygame.MOUSEMOTION:
            for index, rect in enumerate(self.buttons):
                if rect.collidepoint(event.pos):
                    self.selected = index
                    break

        elif (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
        ):
            for index, rect in enumerate(self.buttons):
                if rect.collidepoint(event.pos):
                    self._activate(index)
                    break

    def draw(self) -> None:
        """Draw frozen gameplay and pause controls."""
        screen = self.app.screen

        # Frozen gameplay screenshot.
        screen.blit(self.background, (0, 0))

        # Darken the gameplay.
        screen.blit(self.overlay, (0, 0))

        # Central panel.
        screen.blit(self.panel, self.panel_rect)

        # Title and subtitle.
        screen.blit(self.title, self.title_rect)
        screen.blit(self.subtitle, self.subtitle_rect)

        # Buttons.
        for index, rect in enumerate(self.buttons):
            selected = index == self.selected

            if (
                self.btn_on is not None
                and self.btn_off is not None
            ):
                screen.blit(
                    self.btn_on if selected else self.btn_off,
                    rect,
                )
            else:
                pygame.draw.rect(
                    screen,
                    ORANGE if selected else NAVY,
                    rect,
                    border_radius=18,
                )

                pygame.draw.rect(
                    screen,
                    ORANGE,
                    rect,
                    width=3,
                    border_radius=18,
                )

            text = self.button_texts[index]
            shadow = self.button_shadows[index]

            text_rect = text.get_rect(
                center=rect.center
            )

            screen.blit(
                shadow,
                text_rect.move(2, 2),
            )

            screen.blit(text, text_rect)

        # Keyboard hint.
        screen.blit(self.hint, self.hint_rect)
