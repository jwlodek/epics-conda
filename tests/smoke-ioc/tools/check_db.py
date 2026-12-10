"""Validate the IOC's databases against its built DBD.

.substitutions files are expanded with msi first. Every macro is given a
placeholder value so dbExpand can check record types, field names and values.
Usage: python tools/check_db.py APP_NAME   (run after `pixi run build`)
"""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

TOP = Path(__file__).resolve().parent.parent
MACRO = re.compile(r"\$[({]([A-Za-z_][A-Za-z0-9_]*)")


def macro_args(text: str) -> list[str]:
    args = []
    for name in sorted(set(MACRO.findall(text))):
        args += ["-S", f"{name}={name}"]
    return args


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    dbd = TOP / "dbd" / f"{sys.argv[1]}.dbd"
    if not dbd.exists():
        print(f"{dbd.relative_to(TOP)} not found; run `pixi run build` first", file=sys.stderr)
        return 1
    base_db = Path(os.environ["EPICS_BASE"]) / "db"

    failures = 0
    for db_dir in sorted(TOP.glob("*App/Db")):
        includes = ["-I", str(db_dir), "-I", str(base_db)]
        for source in sorted(db_dir.iterdir()):
            if source.suffix == ".substitutions":
                expanded = run(["msi", *includes, "-S", str(source)])
                if expanded.returncode != 0:
                    print(f"FAIL {source.relative_to(TOP)} (msi)\n{expanded.stderr}")
                    failures += 1
                    continue
                text = expanded.stdout
            elif source.suffix in (".db", ".template", ".vdb"):
                text = source.read_text()
            else:
                continue
            with tempfile.TemporaryDirectory() as tmp:
                db_file = Path(tmp) / "check.db"
                db_file.write_text(text)
                result = run(
                    ["dbExpand", *includes, *macro_args(text), "-o", str(Path(tmp) / "out.db"), str(dbd), str(db_file)]
                )
            if result.returncode != 0:
                print(f"FAIL {source.relative_to(TOP)}\n{result.stdout}{result.stderr}")
                failures += 1
            else:
                print(f"ok   {source.relative_to(TOP)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
