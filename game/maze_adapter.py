"""Adapt the assigned A-Maze-ing package to our own stable game format.

Contract:
  * walls[row][col] is a four-bit WALL MASK, not a wall/empty boolean.
  * Expected bit convention: 1=N, 2=E, 4=S, 8=W.
  * player_start uses (row, column), not pixel coordinates.

IMPORTANT: Check these conventions against your installed .whl before merging.
The constructor arguments below match the signature you inspected earlier.
"""

from dataclasses import dataclass
from typing import Any

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8


class MazeGenerationError(Exception):
    """Raised when maze generation fails or returns unusable data."""


@dataclass(frozen=True)
class MazeData:
    """Portable maze information; the renderer does not import the package."""

    width: int
    height: int
    walls: list[list[int]]
    player_start: tuple[int, int]  # row, column
    seed: int


def _normalize_walls(raw: Any, width: int, height: int) -> list[list[int]]:
    """Validate a height-by-width grid of four-bit wall masks."""
    if not isinstance(raw, (list, tuple)) or len(raw) != height:
        raise MazeGenerationError("Generator returned the wrong number of rows")

    grid: list[list[int]] = []
    for row_index, raw_row in enumerate(raw):
        if not isinstance(raw_row, (list, tuple)) or len(raw_row) != width:
            raise MazeGenerationError(
                f"Generator row {row_index} has the wrong width"
            )
        row: list[int] = []
        for value in raw_row:
            if type(value) is not int or not 0 <= value <= 15:
                raise MazeGenerationError(
                    f"Invalid wall mask in row {row_index}: {value!r}"
                )
            row.append(value)
        grid.append(row)
    return grid


def _has_exit(grid: list[list[int]], row: int, col: int) -> bool:
    """Check whether a cell has at least one in-bounds open side."""
    height = len(grid)
    width = len(grid[0])
    mask = grid[row][col]
    return (
        (row > 0 and not mask & NORTH)
        or (col < width - 1 and not mask & EAST)
        or (row < height - 1 and not mask & SOUTH)
        or (col > 0 and not mask & WEST)
    )


def _center_spawn(grid: list[list[int]]) -> tuple[int, int]:
    """Choose the nearest cell to center that has an open passage."""
    height = len(grid)
    width = len(grid[0])
    center_row, center_col = height // 2, width // 2
    options = sorted(
        ((r, c) for r in range(height) for c in range(width)),
        key=lambda pos: (
            abs(pos[0] - center_row) + abs(pos[1] - center_col),
            pos[0], pos[1],
        ),
    )
    for row, col in options:
        if _has_exit(grid, row, col):
            return row, col
    raise MazeGenerationError("Maze has no playable cell")


def generate_maze(width: int, height: int, seed: int) -> MazeData:
    """Generate an imperfect maze using the external, unmodified package.

    Uses the public API observed in the team's installed-package signature:
    MazeGenerator(size=(width,height), perfect=False, ... , seed=seed).
    The output attribute `.maze` and wall-bit ordering must be verified on
    YOUR assigned wheel (different A-Maze-ing packages have different APIs).
    """
    try:
        from mazegenerator import MazeGenerator
    except ImportError as exc:
        raise MazeGenerationError(
            "Install your assigned mazegenerator wheel before starting the game"
        ) from exc

    try:
        generator = MazeGenerator(
            size=(width, height),
            perfect=False,
            entry_cell=(0, 0),
            exit_cell=(-1, -1),
            seed=seed,
        )
        raw = generator.maze
        walls = _normalize_walls(raw, width, height)
        return MazeData(
            width=width,
            height=height,
            walls=walls,
            player_start=_center_spawn(walls),
            seed=seed,
        )
    except MazeGenerationError:
        raise
    except Exception as exc:
        raise MazeGenerationError(f"Maze generation failed: {exc}") from exc
