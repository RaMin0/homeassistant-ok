"""Print the Home Assistant image tags the integration supports, as a JSON list.

The list is the minimum version from hacs.json plus the most recent minor releases, counted back
from the current stable. Home Assistant publishes one minor release a month and keeps a `YYYY.M`
image tag on the latest patch of each, so the list moves forward without a commit.
"""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STABLE_VERSION_URL = "https://version.home-assistant.io/stable.json"
MINOR_RELEASES = 6


def supported_versions(stable: str, minimum: str, count: int = MINOR_RELEASES) -> list[str]:
    """Return the supported image tags, newest first and ending with the minimum version."""
    newest = _month_index(stable)
    oldest = max(newest - count + 1, _month_index(minimum))
    minors = [f"{index // 12}.{index % 12 + 1}" for index in range(newest, oldest - 1, -1)]
    return [*minors, minimum]


def _month_index(version: str) -> int:
    year, month = version.split(".")[:2]
    if not 1 <= int(month) <= 12:
        msg = f"Unexpected Home Assistant version: {version}"
        raise ValueError(msg)
    return int(year) * 12 + int(month) - 1


def _stable_version() -> str:
    # The server rejects urllib's default user agent.
    request = urllib.request.Request(STABLE_VERSION_URL, headers={"User-Agent": "version-check"})
    with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
        return str(json.load(response)["homeassistant"]["default"])


def main() -> int:
    """Write the supported versions to stdout."""
    minimum = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))["homeassistant"]
    sys.stdout.write(json.dumps(supported_versions(_stable_version(), minimum)) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
