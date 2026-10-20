from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
ASSET_DIR = BASE_DIR / "assets" / "backgrounds" /"sprites"
import pygame

class PlayerRenderer:
    def __init__(self):
        self.player_path = ASSET_DIR / "pac-man-chomp.gif"
        if not self.player_path.is_file():
            raise FileNotFoundError(f"Missing asset: {self.player_path}")

        player = pygame.image.load(str(self.player_path)).convert_alpha()