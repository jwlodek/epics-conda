"""Write configure/RELEASE.local pointing EPICS_BASE at the active pixi environment."""

import os
import sys
from pathlib import Path

TOP = Path(__file__).resolve().parent.parent


def main() -> int:
    base = os.environ.get("EPICS_BASE")
    if not base:
        print("EPICS_BASE is not set; run this through `pixi run configure`", file=sys.stderr)
        return 1
    release = TOP / "configure" / "RELEASE.local"
    content = f"EPICS_BASE={Path(base).as_posix()}\n"
    if not release.exists() or release.read_text() != content:
        release.write_text(content)
    return 0


if __name__ == "__main__":
    sys.exit(main())
