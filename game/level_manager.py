"""Select game levels and request their maze data from MazeAdapter."""

import secrets
from typing import Any

from game.maze_adapter import MazeData, generate_maze


class LevelManager:
    """Own current level index and the generated maze for that level."""

    def __init__(self, config: dict[str, Any]) -> None:
        """Receive the already-validated dictionary produced by Parser."""
        self._levels: list[dict[str, int]] = config["levels"]
        self._first_seed: int = config["seed"]
        self.current_index: int = 0
        self.current_maze: MazeData | None = None

    @property
    def level_number(self) -> int:
        """The human-facing level number, starting at 1."""
        return self.current_index + 1

    def load_level(self, index: int) -> MazeData:
        """Generate one level. Level 1 is fixed; later levels are random."""
        if not 0 <= index < len(self._levels):
            raise IndexError(f"Level index {index} is out of range")

        entry = self._levels[index]
        seed = self._first_seed if index == 0 else secrets.randbelow(2**31 - 1) + 1
        # Store state only after successful generation.
        maze = generate_maze(entry["width"], entry["height"], seed)
        self.current_index = index
        self.current_maze = maze
        return maze

    def has_next_level(self) -> bool:
        """Return True if another configured level remains."""
        return self.current_index + 1 < len(self._levels)

    def next_level(self) -> MazeData | None:
        """Generate the next level, or return None after the final level."""
        if not self.has_next_level():
            return None
        return self.load_level(self.current_index + 1)
