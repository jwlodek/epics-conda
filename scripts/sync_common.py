"""Copy the shared helper scripts from templates/recipe/common into each recipe.

Each recipe keeps its own copy so it stays self-contained (and portable to
conda-forge). Run with --check to fail instead of writing when a copy differs.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMON = ROOT / "templates" / "recipe" / "common"
RECIPES = ROOT / "recipes"


def wanted_files(recipe_dir: Path) -> list[str]:
    names = []
    if (recipe_dir / "build.sh").exists() or (recipe_dir / "build.bat").exists():
        names += ["epics-common.sh", "epics-common.bat"]
    if "install-op.sh" in (recipe_dir / "recipe.yaml").read_text():
        names.append("install-op.sh")
    return names


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale = []
    for recipe in sorted(RECIPES.rglob("recipe.yaml")):
        for name in wanted_files(recipe.parent):
            master = (COMMON / name).read_bytes()
            target = recipe.parent / name
            if target.exists() and target.read_bytes() == master:
                continue
            stale.append(target.relative_to(ROOT))
            if not check:
                target.write_bytes(master)
    for path in stale:
        print(f"{'out of date' if check else 'updated'}: {path}")
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
