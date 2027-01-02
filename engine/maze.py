import copy

from engine.geometry import Position, Direction


WALL_BITS: dict[Direction, int] = {
    Direction.UP: 1,
    Direction.RIGHT: 2,
    Direction.DOWN: 4,
    Direction.LEFT: 8
}


class Maze:
    """A grid of cells. Each cell stores its four walls as one number.

    The cell at column x and row y is grid[y][x].
    """

    def __init__(self, grid: list[list[int]]) -> None:
        """Create a maze from a grid of wall numbers.

        Args:
            grid: A list of rows. Each row is a list of cell numbers.
                The grid is copied, so later changes to the original
                list do not change the maze.

        Raises:
            ValueError: If the grid is empty, or if the rows do not
                all have the same non-zero length.
        """
        if not grid or not grid[0]:
            raise ValueError("The grid is empty.")
        if not all(len(grid[0]) == len(row) for row in grid):
            raise ValueError("All rows of the grid must have the same length.")
        self.grid: list[list[int]] = copy.deepcopy(grid)

    @property
    def width(self) -> int:
        """Return the number of columns."""
        return len(self.grid[0])

    @property
    def height(self) -> int:
        """Return the number of rows."""
        return len(self.grid)

    @property
    def corners(self) -> list[Position]:
        """Return the four corner cells of the maze.

        The order is: top-left, top-right, bottom-left, bottom-right.
        """
        return [
            Position(0, 0),
            Position(self.width - 1, 0),
            Position(0, self.height - 1),
            Position(self.width - 1, self.height - 1)
        ]

    def is_inside(self, position: Position) -> bool:
        """Return True if the position is inside the maze.

        Args:
            position: The cell to check.

        Returns:
            True if the cell is inside the grid, False otherwise.
        """
        return 0 <= position.x < self.width and 0 <= position.y < self.height

    def has_wall(self, position: Position, direction: Direction) -> bool:
        """Return True if the wall on the given side of a cell is closed.

        A position outside the maze counts as a wall.

        Args:
            position: The cell to check.
            direction: The side of the cell to check.

        Returns:
            True if the wall is closed, False if it is open.
        """

        if not self.is_inside(position):
            return True
        cell: int = self.grid[position.y][position.x]
        bit: int = WALL_BITS[direction]
        return cell & bit != 0

    def can_move(self, position: Position, direction: Direction) -> bool:
        """Return True if a move from the position is possible.

        A move is possible when the wall on that side is open and
        the next cell is inside the maze.

        Args:
            position: The cell where the move starts.
            direction: The direction of the move.

        Returns:
            True if the move is possible, False otherwise.
        """

        next_pos: Position = position.moved(direction)
        closed: bool = self.has_wall(position, direction)
        return ((not closed) and self.is_inside(next_pos))
