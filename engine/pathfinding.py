from collections import deque

from engine.geometry import Position, Direction
from engine.maze import Maze


def reachable_cells(maze: Maze, start: Position) -> set[Position]:
    """Return every cell that can be reached from the start cell.

    The search spreads out one step at a time (breadth-first search)
    and only moves through open walls.

    Args:
        maze: The maze to explore.
        start: The cell where the search begins.

    Returns:
        The set of reachable cells, including the start cell.
    """

    visited: set[Position] = {start}
    queue: deque[Position] = deque([start])

    while queue:
        cell = queue.popleft()
        for direction in Direction:
            if maze.can_move(cell, direction):
                neighbour: Position = cell.moved(direction)
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.append(neighbour)
    return visited
