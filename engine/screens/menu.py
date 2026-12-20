"""Main menu: highscores left, logo and buttons center, ghosts right."""

from pathlib import Path

import pygame

from engine.screens.screen import Screen

BASE_DIR = Path(__file__).resolve().parent.parent.parent
ASSET_DIR = BASE_DIR / "assets"

ORANGE = (255, 150, 20)
NAVY = (15, 30, 80)
NAVY_BORDER = (255, 140, 30)
WHITE = (255, 255, 255)
YELLOW = (255, 215, 60)
LABELS = ["START GAME", "INSTRUCTIONS", "EXIT"]

# (file, x anchor in % of stage width (right edge), y center in % of height)
# Comment a line to remove a ghost. Wrong names only show a magenta box.
GHOSTS = [
    ("red_menu.png", 94, 20),
    ("pinc_menu.png", 86, 40),
    ("pac_man_menu.png", 58, 29),
    ("blue_menu.png", 94, 60),
]


def find_asset(filename: str) -> Path | None:
    """Search assets and its subfolders for a file name."""
    direct = ASSET_DIR / filename
    if direct.is_file():
        return direct
    matches = list(ASSET_DIR.rglob(filename))
    return matches[0] if matches else None


def placeholder(size: int) -> pygame.Surface:
    """Magenta box shown when an asset is missing."""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.rect(surf, (255, 0, 255), surf.get_rect(), 3)
    return surf


def load_fit(filename: str, max_w: int, max_h: int) -> pygame.Surface:
    """Load an image scaled to fit INSIDE max_w x max_h, keeping its ratio.

    Missing or unreadable files give a placeholder (no crash).
    """
    max_w, max_h = max(1, int(max_w)), max(1, int(max_h))
    path = find_asset(filename)