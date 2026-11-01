
"""Store the logical state of a Pac-Man game."""

from game.maze_adapter import MazeData, NORTH, EAST, SOUTH, WEST


Position = tuple[int, int]


class GameState:
    """Manage player position, direction, lives, score, and current maze."""

    def __init__(
        self,
        maze: MazeData,
        lives: int = 3,
        level_number: int = 1,
    ) -> None:
        self.maze = maze
        self.lives = lives
        self.score = 0
        self.level_number = level_number

        self.player_start = self.find_player_start()
        self.player_position = self.player_start

        # Direction used by movement logic and sprite rendering.
        self.player_direction = "RIGHT"

    def is_accessible(self, row: int, col: int) -> bool:
        """Check whether a cell has a usable corridor connection."""
        if not (
            0 <= row < self.maze.height
            and 0 <= col < self.maze.width
        ):
            return False

        walls = self.maze.walls
        mask = walls[row][col]

        directions = (
            (-1, 0, NORTH, SOUTH),
            (0, 1, EAST, WEST),
            (1, 0, SOUTH, NORTH),
            (0, -1, WEST, EAST),
        )

        for dr, dc, wall, opposite in directions:
            nr = row + dr
            nc = col + dc

            if not (
                0 <= nr < self.maze.height
                and 0 <= nc < self.maze.width
            ):
                continue

            # Both cells must agree that the passage is open.
            if (
                not (mask & wall)
                and not (walls[nr][nc] & opposite)
            ):
                return True

        return False

    def find_player_start(self) -> Position:
        """Find an accessible cell closest to the maze center."""
        center_row = self.maze.height // 2
        center_col = self.maze.width // 2

        positions = (
            (row, col)
            for row in range(self.maze.height)
            for col in range(self.maze.width)
        )

        ordered_positions = sorted(
            positions,
            key=lambda pos: (
                abs(pos[0] - center_row)
                + abs(pos[1] - center_col)
            ),
        )

        for row, col in ordered_positions:
            if self.is_accessible(row, col):
                return row, col

        raise ValueError("No accessible player spawn in maze")

    def respawn_player(self) -> None:
        """Return Pac-Man to the starting position and direction."""
        self.player_position = self.player_start
        self.player_direction = "RIGHT"

    def load_level(
        self,
        maze: MazeData,
        level_number: int,
    ) -> None:
        """Load a new maze while preserving score and lives."""
        self.maze = maze
        self.level_number = level_number

        self.player_start = self.find_player_start()
        self.respawn_player()
