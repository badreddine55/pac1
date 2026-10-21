from pathlib import Path

import pygame

from game.maze_adapter import (
    MazeData,
    MazeGenerationError,
    generate_maze,
)
from engine.renderer import MazeRenderer
from engine.player import PlayerRenderer
from game.game_state import GameState


BASE_DIR = Path(__file__).resolve().parent.parent
ASSET_DIR = BASE_DIR / "assets" / "backgrounds"


class GameEngine:
    def __init__(self) -> None:
        pygame.init()

        self.width, self.height = pygame.display.get_desktop_sizes()[0]

        self.screen = pygame.display.set_mode(
            (self.width, self.height),
            pygame.FULLSCREEN,
        )
        pygame.display.set_caption("Pac-Man Basketball")

        self.clock = pygame.time.Clock()
        self.running = True

        self.background_menu = self.load_image(
            "Midnight Arena Court with Open Center.png",
            size=(self.width, self.height),
            alpha=False,
        )
        try:
            self.maze_data: MazeData = generate_maze(
                21,
                21,
                seed=42,
            )
        except MazeGenerationError as exc:
            raise SystemExit(f"Maze error: {exc}") from exc

        self.renderer = MazeRenderer(
            screen=self.screen,
            cols=self.maze_data.width,
            rows=self.maze_data.height,
            margin=60,
        )
        # Create the game state once
        self.game_state = GameState(self.maze_data)

        # Load the player sprite once
        self.player_renderer = PlayerRenderer(
            screen=self.screen,
            renderer=self.renderer,
        )

    @staticmethod
    def load_image(
        filename: str,
        size: tuple[int, int] | None = None,
        alpha: bool = True,
    ) -> pygame.Surface:
        path = ASSET_DIR / filename

        if not path.is_file():
            raise FileNotFoundError(f"Missing asset: {path}")

        image = pygame.image.load(str(path))
        image = image.convert_alpha() if alpha else image.convert()

        if size is not None:
            image = pygame.transform.smoothscale(image, size)

        return image

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

    def draw(self) -> None:
        self.screen.blit(self.background_menu, (0, 0))
        self.renderer.draw_maze(self.maze_data.walls)
        self.player_renderer.draw(
            self.game_state.player_position
        )
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.handle_events()

            if not self.running:
                break

            self.draw()
            
            self.clock.tick(60)


if __name__ == "__main__":
    try:
        GameEngine().run()
    finally:
        pygame.quit()