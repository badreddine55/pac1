import random

from engine.geometry import Position
from engine.maze import Maze
from engine.pathfinding import reachable_cells


def find_player_start(maze: Maze) -> Position:
    """Return the cell where the player starts.

    The start is the reachable cell nearest to the centre of the maze.
    If the centre cell is open, it is the start. If two cells are at
    the same distance, the smallest y wins, then the smallest x.

    Args:
        maze: The maze of the level.

    Returns:
        The position of the player start.
    """

    centre: Position = Position(maze.width // 2, maze.height // 2)
    reachable: set[Position] = reachable_cells(maze, Position(0, 0))
    nearest = min(
        reachable,
        key=lambda cell: (
            abs(cell.x - centre.x) + abs(cell.y - centre.y),
            cell.y,
            cell.x,
        ),
    )
    return nearest


def find_pacgum_cells(
    maze: Maze, start: Position, max_count: int, seed: int
) -> set[Position]:
    """Return the cells that hold a pacgum (a small dot).

    Every reachable cell gets a pacgum, except the four corners
    (super-pacgums and ghosts) and the player start. If there are more
    cells than max_count, max_count cells are chosen at random. The same
    seed always gives the same cells.

    Args:
        maze: The maze of the level.
        start: The cell where the player starts.
        max_count: The maximum number of pacgums.
        seed: Seed of the random choice.

    Returns:
        The set of cells with a pacgum.
    """
    reachable: set[Position] = reachable_cells(maze, Position(0, 0))
    excluded: set[Position] = {start} | set(maze.corners)
    pacgum_cells: set[Position] = reachable - excluded
    if len(pacgum_cells) <= max_count:
        return pacgum_cells
    sorted_cells: list[Position] = sorted(
        pacgum_cells, key=lambda cell: (cell.y, cell.x)
    )
    random_gen = random.Random(seed)
    picked_cells: list[Position] = random_gen.sample(sorted_cells, k=max_count)
    return set(picked_cells)
