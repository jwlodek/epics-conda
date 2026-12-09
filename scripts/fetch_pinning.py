"""Download conda-forge's global pinning so local and CI builds use the same variants."""

import sys
import time
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/conda-forge/conda-forge-pinning-feedstock/main/recipe/conda_build_config.yaml"
DEST = Path(__file__).resolve().parent.parent / ".ci" / "conda_build_config.yaml"
MAX_AGE = 24 * 3600
# These conflict with passing channels on the rattler-build command line.
DROP_KEYS = ("channel_sources:", "channel_targets:")


def strip_keys(text: str) -> str:
    out, skipping = [], False
    for line in text.splitlines(keepends=True):
        if line[:1] not in (" ", "\t", "\n", "#", ""):
            skipping = line.startswith(DROP_KEYS)
        if not skipping:
            out.append(line)
    return "".join(out)


def main() -> int:
    force = "--force" in sys.argv[1:]
    if not force and DEST.exists() and time.time() - DEST.stat().st_mtime < MAX_AGE:
        return 0
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(URL, timeout=60) as response:
        data = response.read().decode()
    tmp = DEST.with_suffix(".tmp")
    tmp.write_text(strip_keys(data))
    tmp.replace(DEST)
    print(f"Updated {DEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
