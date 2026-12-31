from mazegenerator import MazeGenerator
from engine.geometry import Position
from engine.maze import Maze
from engine.errors import MazeError
from engine.pathfinding import reachable_cells


def check_maze(maze: Maze) -> None:
    """Check that the maze is usable for a Pac-Man level.

    The search starts from the top-left corner. The four corners and
    every open cell must be reachable. The fully closed cells (value 15,
    the "42" pattern) are not counted.

    Args:
        maze: The maze to check.

    Raises:
        MazeError: If a corner or an open cell cannot be reached.
    """

    reachable: set[Position] = reachable_cells(maze, Position(0, 0))
    corners: list[Position] = [
        Position(0, 0),
        Position(maze.width - 1, 0),
        Position(0, maze.height - 1),
        Position(maze.width - 1, maze.height - 1),
    ]
    for corner in corners:
        if corner not in reachable:
            raise MazeError(
                f"Corner ({corner.x}, {corner.y}) cannot be reached.")
    open_count: int = 0
    for row in maze.grid:
        for value in row:
            if value != 15:
                open_count += 1
    if open_count != len(reachable):
        raise MazeError(
            f"Only {len(reachable)} of {open_count} open cells can be reached."
        )


def generate_maze(width: int, height: int, seed: int) -> Maze:
    """Generate a Pac-Man maze with the assigned maze package.

    The entry is the top-left corner and the exit is the bottom-right
    corner. The maze is not perfect, so it has loops.

    Args:
        width: Number of columns.
        height: Number of rows.
        seed: Seed for the generator. 0 means a random maze.

    Returns:
        The generated maze.

    Raises:
        MazeError: If the maze package fails or gives an invalid grid.
    """

    try:
        generator = MazeGenerator(
            size=(width, height),
            perfect=False,
            entry_cell=(0, 0),
            exit_cell=(width - 1, height - 1),
            seed=seed,
        )
        maze_grid = generator.maze
        maze = Maze(grid=maze_grid)
    except Exception as error:
        raise MazeError(
            f"Cannot generate a {width}x{height} maze (seed {seed}): {error}"
        ) from error

    check_maze(maze)
    return maze
