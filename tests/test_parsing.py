"""Tests for engine.parsing."""

from pathlib import Path
from typing import Any

import pytest

from engine.parsing import ParseError, Parser


def load(tmp_path: Path, text: str) -> dict[str, Any]:
    """Write text to a config file and parse it."""
    file = tmp_path / "config.json"
    file.write_text(text, encoding="utf-8")
    return Parser().parse(str(file))


def test_empty_object_gives_defaults(tmp_path: Path) -> None:
    config = load(tmp_path, "{}")
    assert config["lives"] == 3
    assert config["points_per_ghost"] == 200
    assert config["highscore_filename"] == "highscores.json"
    assert len(config["levels"]) == 10


def test_comments_are_ignored(tmp_path: Path) -> None:
    text = '# hello\n{\n  // lives\n  "lives": 5\n}\n'
    assert load(tmp_path, text)["lives"] == 5


def test_out_of_range_is_clamped(tmp_path: Path) -> None:
    assert load(tmp_path, '{"lives": 1000}')["lives"] == 99
    assert load(tmp_path, '{"lives": 0}')["lives"] == 1


@pytest.mark.parametrize("bad", ['"3"', "3.5", "true", "null", "[1]"])
def test_wrong_type_gives_default(tmp_path: Path, bad: str) -> None:
    assert load(tmp_path, f'{{"lives": {bad}}}')["lives"] == 3


def test_unknown_keys_are_ignored(tmp_path: Path) -> None:
    assert "banana" not in load(tmp_path, '{"banana": 1}')


@pytest.mark.parametrize("bad", ['"x.txt"', '""', "42", '"a\\u0000.json"'])
def test_bad_filename_gives_default(tmp_path: Path, bad: str) -> None:
    config = load(tmp_path, f'{{"highscore_filename": {bad}}}')
    assert config["highscore_filename"] == "highscores.json"


def test_good_filename_is_kept(tmp_path: Path) -> None:
    config = load(tmp_path, '{"highscore_filename": "scores/a.json"}')
    assert config["highscore_filename"] == "scores/a.json"


def test_levels_are_clamped_and_padded(tmp_path: Path) -> None:
    config = load(tmp_path, '{"levels": [{"width": 3, "height": 999}, 7]}')
    assert config["levels"][0] == {"width": 9, "height": 50}
    assert config["levels"][1] == {"width": 17, "height": 17}
    assert len(config["levels"]) == 10


def test_too_many_levels_are_cut(tmp_path: Path) -> None:
    levels = ",".join(['{"width": 15, "height": 15}'] * 80)
    assert len(load(tmp_path, f'{{"levels": [{levels}]}}')["levels"]) == 50


def test_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ParseError):
        Parser().parse(str(tmp_path / "nope.json"))


def test_directory_instead_of_file(tmp_path: Path) -> None:
    with pytest.raises(ParseError):
        Parser().parse(str(tmp_path))


@pytest.mark.parametrize("text", ["{", "[1, 2]", "42", '{"a": 1,}'])
def test_broken_json_raises(tmp_path: Path, text: str) -> None:
    with pytest.raises(ParseError):
        load(tmp_path, text)


def test_binary_file_raises(tmp_path: Path) -> None:
    file = tmp_path / "bin.json"
    file.write_bytes(b"\xff\xfe\x00\x80")
    with pytest.raises(ParseError):
        Parser().parse(str(file))


def test_deep_nesting_raises(tmp_path: Path) -> None:
    with pytest.raises(ParseError):
        load(tmp_path, "[" * 100_000)


def test_empty_file_gives_defaults(tmp_path: Path) -> None:
    assert load(tmp_path, "# only a comment\n")["lives"] == 3
