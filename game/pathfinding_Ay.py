"""Maze helpers shared by the player and the ghosts."""

from collections import deque

from game.maze_adapter import NORTH, EAST, SOUTH, WEST, MazeData

Cell = tuple[int, int]  # (col, row)

DIRECTIONS: dict[int, Cell] = {
    NORTH: (0, -1),
    EAST: (1, 0),
    SOUTH: (0, 1),
    WEST: (-1, 0),
}

OPPOSITE: dict[int, int] = {
    NORTH: SOUTH,
    SOUTH: NORTH,
    EAST: WEST,
    WEST: EAST,
}


def can_move(maze: MazeData, col: int, row: int, direction: int) -> bool:
    """Return True if Pac-Man can leave (col, row) in this direction."""
    dx, dy = DIRECTIONS[direction]
    nc, nr = col + dx, row + dy

    if not (0 <= nc < maze.width and 0 <= nr < maze.height):
        return False
    if maze.walls[row][col] & direction:
        return False
    if maze.walls[nr][nc] & OPPOSITE[direction]:
        return False
    return True


def reachable_cells(maze: MazeData, start: Cell) -> set[Cell]:
    """Return every cell that can be reached from start."""
    seen = {start}
    queue = deque([start])
    while queue:
        col, row = queue.popleft()
        for direction, (dx, dy) in DIRECTIONS.items():
            nxt = (col + dx, row + dy)
            if nxt not in seen and can_move(maze, col, row, direction):
                seen.add(nxt)
                queue.append(nxt)
    return seen

def largest_region(maze: MazeData) -> set[Cell]:
    """Return the biggest group of cells connected to each other."""
    seen: set[Cell] = set()
    best: set[Cell] = set()
    for row in range(maze.height):
        for col in range(maze.width):
            if (col, row) in seen:
                continue
            region = reachable_cells(maze, (col, row))
            seen |= region
            if len(region) > len(best):
                best = region
    return best

def bfs_path(maze: MazeData, start: Cell, goal: Cell) -> list[Cell]:
    """Return the shortest path from start to goal, or [] if none."""
    came_from: dict[Cell, Cell | None] = {start: None}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        if cell == goal:
            break
        col, row = cell
        for direction, (dx, dy) in DIRECTIONS.items():
            nxt = (col + dx, row + dy)
            if nxt not in came_from and can_move(maze, col, row, direction):
                came_from[nxt] = cell
                queue.append(nxt)

    if goal not in came_from:
        return []

    path: list[Cell] = []
    node: Cell | None = goal
    while node is not None:
        path.append(node)
        node = came_from[node]
    return path[::-1]