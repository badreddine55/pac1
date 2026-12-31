"""Entry point: python3 pac-man.py config.json"""

import sys

# from engine.parsing import ParseError, Parser
# from engine.maze import Maze
# from engine.geometry import Position, Direction
# from engine.maze_loader import generate_maze, check_maze


def main() -> int:
    """Check the arguments, load the config and return an exit code."""
    if len(sys.argv) != 2:
        print("Usage: python3 pac-man.py <config.json>", file=sys.stderr)
        return 1
    # try:
    #     config = Parser().parse(sys.argv[1])
    # except ParseError as error:
    #     print(error, file=sys.stderr)
    #     return 1

    # TODO: start the game here

    return 0


if __name__ == "__main__":
    sys.exit(main())
