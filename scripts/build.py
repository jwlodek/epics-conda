"""Build recipes with rattler-build into the channel directory.

Usage: pixi run build [RECIPE ...] [-- EXTRA RATTLER-BUILD ARGS]

The output directory doubles as a local channel. If EPICS_CHANNEL_URL is set,
that channel is searched before conda-forge so already-published packages are
reused and skipped.
"""

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECIPES = ROOT / "recipes"
PINNING = ROOT / ".ci" / "conda_build_config.yaml"


def main() -> int:
    argv = sys.argv[1:]
    extra: list[str] = []
    if "--" in argv:
        split = argv.index("--")
        argv, extra = argv[:split], argv[split + 1 :]

    parser = argparse.ArgumentParser()
    parser.add_argument("recipes", nargs="*", help="recipe directory names (default: all)")
    parser.add_argument(
        "--output-dir",
        default=os.environ.get("EPICS_OUTPUT_DIR", str(ROOT / "channel")),
    )
    args = parser.parse_args(argv)

    cmd = [
        "rattler-build",
        "build",
        "--variant-config",
        str(PINNING),
        "--output-dir",
        args.output_dir,
        "--skip-existing=all",
        "--noarch-build-platform",
        "linux-64",
    ]
    channel_url = os.environ.get("EPICS_CHANNEL_URL")
    if channel_url:
        cmd += ["--channel", channel_url]
    cmd += ["--channel", "conda-forge"]

    if args.recipes:
        for name in args.recipes:
            recipe = RECIPES / name
            if not (recipe / "recipe.yaml").is_file():
                parser.error(f"no recipe at {recipe}")
            cmd += ["--recipe", str(recipe)]
    else:
        cmd += ["--recipe-dir", str(RECIPES)]
    cmd += extra

    env = os.environ.copy()
    if platform.system() == "Darwin" and "CONDA_BUILD_SYSROOT" not in env and shutil.which("xcrun"):
        env["CONDA_BUILD_SYSROOT"] = subprocess.check_output(
            ["xcrun", "--show-sdk-path"], text=True
        ).strip()

    print("+", " ".join(cmd), flush=True)
    return subprocess.call(cmd, env=env)


if __name__ == "__main__":
    sys.exit(main())
