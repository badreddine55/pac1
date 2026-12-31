"""Load and display the top ten scores."""

import json
from pathlib import Path
from typing import TYPE_CHECKING

import pygame

from ui.screens.menu_page import MenuPage

if TYPE_CHECKING:
    from ui.app import App


def read_scores(path: Path) -> list[str]:
    """Read up to ten highest scores from a JSON list of name/score pairs."""
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return ["No scores yet"]
    except (OSError, ValueError, RecursionError):
        return ["Could not read scores"]
    if not isinstance(records, list):
        return ["Invalid score file"]

    scores: list[tuple[str, int]] = []
    for record in records:
        if not isinstance(record, dict):
            continue
        name = record.get("name")
        score = record.get("score")
        if isinstance(name, str) and type(score) is int and score >= 0:
            clean = " ".join(name.replace("\0", "").split())
            if clean:
                scores.append((clean[:16], score))
    if records and not scores:
        return ["Invalid score entries"]
    scores.sort(key=lambda pair: pair[1], reverse=True)
    return [
        f"{rank}.   {name}    {score:,}"
        for rank, (name, score) in enumerate(scores[:10], 1)
    ] or ["No scores yet"]


class Highscores(MenuPage):
    """Refresh scores every time the player opens the leaderboard."""

    def __init__(self, app: "App", background: pygame.Surface) -> None:
        super().__init__(app, background)
        filename = app.config.get("highscore_filename")
        if not isinstance(filename, str) or not filename.strip():
            filename = "highscores.json"
        self.title = "HIGHSCORES"
        self.lines = read_scores(Path(filename))
