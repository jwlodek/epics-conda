"""Check the newest build of every package in the channel.

Fails on:
- a file path shipped by more than one package (per platform, noarch included)
- binaries linking pvAccessCPP-era libraries (PVAccess must come from PVXS)
- static libraries or test programs
- screen packages installing outside share/epics/op/
"""

import json
import re
import sys
import tarfile
import tempfile
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import lief
import zstandard

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN_LIBS = {"pvAccess", "pvAccessIOC", "pvAccessCA", "qsrv", "pvData", "pvDatabase", "pvaClient"}
SCREEN_PACKAGE = re.compile(r"-op-(adl|edl|ui|opi|bob)$")
BINARY_MAGIC = (
    b"\x7fELF",
    b"\xfe\xed\xfa\xce",
    b"\xfe\xed\xfa\xcf",
    b"\xce\xfa\xed\xfe",
    b"\xcf\xfa\xed\xfe",
    b"\xca\xfe\xba\xbe",
    b"MZ",
)

lief.logging.disable()


def version_key(version: str) -> tuple:
    return tuple(int(p) if p.isdigit() else -1 for p in re.split(r"[.\-_]", version))


def newest_packages(subdir: Path) -> dict[str, Path]:
    repodata = json.loads((subdir / "repodata.json").read_text())
    best: dict[str, tuple] = {}
    for filename, record in repodata.get("packages.conda", {}).items():
        key = (version_key(record["version"]), record["build_number"])
        if record["name"] not in best or key > best[record["name"]][0]:
            best[record["name"]] = (key, subdir / filename)
    return {name: path for name, (_, path) in best.items()}


def iter_pkg_files(conda_file: Path):
    with ZipFile(conda_file) as archive:
        member = next(n for n in archive.namelist() if n.startswith("pkg-"))
        with archive.open(member) as raw:
            reader = zstandard.ZstdDecompressor().stream_reader(raw)
            with tarfile.open(fileobj=reader, mode="r|") as tar:
                for info in tar:
                    data = tar.extractfile(info).read() if info.isfile() else None
                    yield info.name, data


def linked_libraries(data: bytes) -> list[str]:
    with tempfile.NamedTemporaryFile() as tmp:
        tmp.write(data)
        tmp.flush()
        binary = lief.parse(tmp.name)
    if binary is None:
        return []
    if isinstance(binary, lief.PE.Binary):
        return [imp.name for imp in binary.imports]
    return [lib if isinstance(lib, str) else lib.name for lib in binary.libraries]


def lib_stem(name: str) -> str:
    base = name.replace("\\", "/").rsplit("/", 1)[-1]
    if base.startswith("lib"):
        base = base[3:]
    return base.split(".", 1)[0]


def check_package(name: str, conda_file: Path, paths: dict[str, set[str]]) -> list[str]:
    problems = []
    is_screens = SCREEN_PACKAGE.search(name) is not None
    for path, data in iter_pkg_files(conda_file):
        paths[path].add(name)
        parts = path.split("/")
        if is_screens and not path.startswith("share/epics/op/"):
            problems.append(f"{name}: screen package installs {path}")
        if path.endswith(".a") and "lib" in parts:
            problems.append(f"{name}: static library {path}")
        if len(parts) == 4 and parts[:2] == ["epics", "bin"] and parts[3].lower().startswith("test"):
            problems.append(f"{name}: test program {path}")
        if data and data.startswith(BINARY_MAGIC):
            bad = sorted({lib for lib in linked_libraries(data) if lib_stem(lib) in FORBIDDEN_LIBS})
            if bad:
                problems.append(f"{name}: {path} links {', '.join(bad)}")
    return problems


def main() -> int:
    channel = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "channel"
    noarch = newest_packages(channel / "noarch") if (channel / "noarch" / "repodata.json").exists() else {}
    subdirs = [d for d in sorted(channel.iterdir()) if d.is_dir() and d.name != "noarch" and (d / "repodata.json").exists()]

    problems: list[str] = []
    for subdir in subdirs or [channel / "noarch"]:
        packages = dict(noarch)
        if subdir.name != "noarch":
            packages.update(newest_packages(subdir))
        paths: dict[str, set[str]] = defaultdict(set)
        for name, conda_file in sorted(packages.items()):
            problems += check_package(name, conda_file, paths)
        for path, owners in sorted(paths.items()):
            if len(owners) > 1:
                problems.append(f"{subdir.name}: {path} shipped by {', '.join(sorted(owners))}")
        print(f"{subdir.name}: checked {len(packages)} packages")

    for problem in dict.fromkeys(problems):
        print(f"ERROR {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
