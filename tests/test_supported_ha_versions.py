from __future__ import annotations

import runpy
from pathlib import Path

import pytest

# Some Home Assistant images ship an unrelated `tools` package, so load the script by path.
_SCRIPT = Path(__file__).resolve().parents[1] / "tools/supported_ha_versions.py"
supported_versions = runpy.run_path(str(_SCRIPT))["supported_versions"]


def test_window_ends_with_the_minimum_version() -> None:
    assert supported_versions("2026.12.3", "2025.12.5") == [
        "2026.12",
        "2026.11",
        "2026.10",
        "2026.9",
        "2026.8",
        "2026.7",
        "2025.12.5",
    ]


def test_window_slides_across_a_new_year() -> None:
    assert supported_versions("2027.1.0", "2025.12.5") == [
        "2027.1",
        "2026.12",
        "2026.11",
        "2026.10",
        "2026.9",
        "2026.8",
        "2025.12.5",
    ]


def test_window_does_not_go_below_the_minimum_version() -> None:
    assert supported_versions("2027.2.1", "2026.12.2") == [
        "2027.2",
        "2027.1",
        "2026.12",
        "2026.12.2",
    ]


def test_unexpected_version_format_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unexpected Home Assistant version"):
        supported_versions("2027.13.0", "2025.12.5")
