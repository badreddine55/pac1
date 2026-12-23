"""Basic types used by the engine: Direction and Position.

The grid starts at the top-left corner. The x value grows to the right
and the y value grows down, like rows on a screen.
"""

from enum import Enum
from typing import NamedTuple


class Direction(Enum):
    """The four possible moves.

    Each value is a tuple (dx, dy): how x and y change in one step.
    """

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def dx(self) -> int:
        """Return the change in x for one step."""
        return self.value[0]

    @property
    def dy(self) -> int:
        """Return the change in y for one step."""
        return self.value[1]

    @property
    def opposite(self) -> "Direction":
        """Return the direction that goes the other way."""
        return Direction((-self.dx, -self.dy))


class Position(NamedTuple):
    """A cell of the grid.

    Attributes:
        x: Column number, counted from the left.
        y: Row number, counted from the top.
    """

    x: int
    y: int

    def moved(self, direction: Direction) -> "Position":
        """Return the neighbour cell in the given direction.

        This method does not check walls or the edge of the maze.

        Args:
            direction: The direction of the step.

        Returns:
            A new Position, one step away from this one.
        """
        new_x = self.x + direction.dx
        new_y = self.y + direction.dy
        return Position(new_x, new_y)
