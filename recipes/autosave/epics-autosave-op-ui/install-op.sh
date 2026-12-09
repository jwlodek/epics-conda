#!/bin/bash
# Master copy: templates/recipe/common/install-op.sh (sync with `pixi run sync-common`).
set -euxo pipefail

# Autoconverted screens go in first so hand-maintained ones with the same name win.
src="${SRC_DIR}/${OP_DIR}/${OP_TYPE}"
dest="${PREFIX}/share/epics/op/${OP_TYPE}"
mkdir -p "${dest}"
for dir in "${src}/autoconvert" "${src}"; do
    [[ -d "${dir}" ]] || continue
    find "${dir}" -maxdepth 1 -type f ! -name Makefile ! -name '.*' -exec cp {} "${dest}/" \;
done
