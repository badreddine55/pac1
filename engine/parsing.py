"""Configuration file parser and validator for the Pac-Man game."""

import json
import sys
from typing import Any, ClassVar


class ParseError(Exception):
    """Fatal configuration error: the game cannot start."""

    def __init__(self, cause: str) -> None:
        """Store the cause and build the message shown to the user."""
        super().__init__(f"ERROR: {cause}")
        self.cause: str = cause


def warn(message: str) -> None:
    """Print a non-fatal configuration problem on stderr."""
    print(f"[config] {message}", file=sys.stderr)


class Parser:
    """Read a config file and return a fully valid configuration.

    Fatal problems (missing file, broken JSON) raise ParseError.
    Anything else never crashes: a missing key or a wrong type gives the
    default, a number out of range is clamped. Each fix is printed.
    Unknown keys are ignored.
    """

    # key: (default, min, max)
    INT_RULES: ClassVar[dict[str, tuple[int, int, int]]] = {
        "lives": (3, 1, 99),
        "pacgum": (42, 1, 10_000),
        "points_per_pacgum": (10, 0, 1_000_000),
        "points_per_super_pacgum": (50, 0, 1_000_000),
        "points_per_ghost": (200, 0, 1_000_000),
        "seed": (42, 0, 2**31 - 1),
        "level_max_time": (90, 1, 3600),
        "ghost_edible_duration": (8, 1, 60),
        "ghost_respawn_delay": (5, 1, 60),
    }
    DEFAULT_HIGHSCORE_FILE: ClassVar[str] = "highscores.json"
    MIN_LEVELS: ClassVar[int] = 10
    MAX_LEVELS: ClassVar[int] = 50
    # TODO: test these limits with the assigned A-Maze-ing package
    # (PERFECT=False) and adjust them to what the generator supports.
    MIN_SIZE: ClassVar[int] = 9
    MAX_SIZE: ClassVar[int] = 50

    def parse(self, path: str) -> dict[str, Any]:
        """Load the config file and return the validated configuration.

        Args:
            path: Path to the configuration file.

        Returns:
            A dict where every key is present and valid.

        Raises:
            ParseError: If the file cannot be read or is not valid JSON.
        """
        data = self._load_json(path)
        config: dict[str, Any] = {}
        for key, (default, low, high) in self.INT_RULES.items():
            config[key] = self._check_int(
                key, data.get(key), default, low, high
            )
        config["highscore_filename"] = self._check_filename(
            data.get("highscore_filename")
        )
        config["levels"] = self._check_levels(data)
        return config

    # ------------------------------------------------------------------
    # Reading the file
    # ------------------------------------------------------------------

    @staticmethod
    def _strip_comments(text: str) -> str:
        """Blank out whole-line comments ('#' or '//').

        Lines are blanked, not removed, so JSON error messages still
        show the right line number.
        """
        return "\n".join(
            "" if line.lstrip().startswith(("#", "//")) else line
            for line in text.splitlines()
        )

    def _load_json(self, path: str) -> dict[str, Any]:
        """Read the file, remove comments and return the top-level dict."""
        try:
            # utf-8-sig also accepts files saved with a BOM.
            with open(path, "r", encoding="utf-8-sig") as file:
                raw = file.read()
        except FileNotFoundError:
            raise ParseError(f"File not found: {path}") from None
        except (OSError, UnicodeDecodeError) as error:
            raise ParseError(f"Cannot read '{path}': {error}") from None

        clean = self._strip_comments(raw)
        if not clean.strip():
            warn(f"'{path}' is empty. Using all defaults")
            return {}

        try:
            data: Any = json.loads(clean)
        except json.JSONDecodeError as error:
            raise ParseError(
                f"Invalid JSON in '{path}' (line {error.lineno}, "
                f"column {error.colno}): {error.msg}"
            ) from None
        except (RecursionError, ValueError) as error:
            raise ParseError(f"Invalid value in '{path}': {error}") from None

        if not isinstance(data, dict):
            raise ParseError(
                "Config top level must be a JSON object, "
                f"got {type(data).__name__}"
            )
        return data

    # ------------------------------------------------------------------
    # Validating the values
    # ------------------------------------------------------------------

    @staticmethod
    def _check_int(
        label: str, value: Any, default: int, low: int, high: int
    ) -> int:
        """Return value if it is an int in [low, high].

        Missing or wrong type gives the default. Out of range is clamped
        to the nearest limit.
        """
        if value is None:
            warn(f"{label}: missing. Using default {default}")
            return default
        # type() and not isinstance(): isinstance(True, int) is True.
        if type(value) is not int:
            warn(
                f"{label}: expected an integer, got {value!r}. "
                f"Using default {default}"
            )
            return default
        if not low <= value <= high:
            clamped = max(low, min(value, high))
            warn(
                f"{label}: {value} is outside [{low}, {high}]. "
                f"Using {clamped}"
            )
            return clamped
        return value

    def _check_filename(self, value: Any) -> str:
        """Return the highscore file name, or the default if unusable.

        Only the shape of the name is checked. Real I/O errors are the
        job of the highscore manager when it loads and saves.
        """
        default = self.DEFAULT_HIGHSCORE_FILE
        if value is None:
            warn(f"highscore_filename: missing. Using default '{default}'")
            return default
        if not isinstance(value, str):
            warn(
                f"highscore_filename: expected a string, got {value!r}. "
                f"Using default '{default}'"
            )
            return default

        name = value.strip()
        # A null byte would make open() raise later.
        if not name.lower().endswith(".json") or "\0" in name:
            warn(
                f"highscore_filename: {value!r} must be a name ending "
                f"with '.json'. Using default '{default}'"
            )
            return default
        return name

    def _default_level(self, index: int) -> dict[str, int]:
        """Return the default level for a 0-based index (sizes grow)."""
        size = min(self.MAX_SIZE, 15 + 2 * index)
        return {"width": size, "height": size}

    def _check_levels(self, data: dict[str, Any]) -> list[dict[str, int]]:
        """Return a list of valid levels (at least MIN_LEVELS).

        Accepts the key 'levels' (preferred) or 'level'.
        """
        raw: Any = data.get("levels", data.get("level"))
        if not isinstance(raw, list) or not raw:
            warn("levels: missing, empty or not a list. Using default levels")
            return [self._default_level(i) for i in range(self.MIN_LEVELS)]

        if len(raw) > self.MAX_LEVELS:
            warn(f"levels: {len(raw)} given, keeping the first "
                 f"{self.MAX_LEVELS}")
            raw = raw[: self.MAX_LEVELS]

        levels: list[dict[str, int]] = []
        for i, entry in enumerate(raw):
            default = self._default_level(i)
            if not isinstance(entry, dict):
                warn(f"level {i + 1}: expected an object, got {entry!r}")
                entry = {}
            levels.append({
                dim: self._check_int(
                    f"level {i + 1} {dim}", entry.get(dim), default[dim],
                    self.MIN_SIZE, self.MAX_SIZE,
                )
                for dim in ("width", "height")
            })

        if len(levels) < self.MIN_LEVELS:
            warn(f"levels: only {len(levels)} given, {self.MIN_LEVELS} "
                 "required. Adding default levels")
            levels.extend(
                self._default_level(i)
                for i in range(len(levels), self.MIN_LEVELS)
            )
        return levels
