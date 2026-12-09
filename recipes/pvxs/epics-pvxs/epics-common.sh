# Shared build helpers for EPICS module recipes.
# Master copy: templates/recipe/common/epics-common.sh (sync with `pixi run sync-common`).

epics_begin() {
    EPICS_BUILD_MARKER="${SRC_DIR}/.epics-build-start"
    touch "${EPICS_BUILD_MARKER}"
}

# Usage: epics_write_release [MACRO ...]  (each dependency macro points at EPICS_BASE)
epics_write_release() {
    rm -f configure/RELEASE*.local
    {
        echo "EPICS_BASE=${EPICS_BASE}"
        local macro
        for macro in "$@"; do
            echo "${macro}=${EPICS_BASE}"
        done
    } > configure/RELEASE
}

# Append module-specific settings to configure/CONFIG_SITE.local after calling this.
epics_write_config_site() {
    rm -f configure/CONFIG_SITE*.local
    if ! grep -q 'configure/CONFIG_SITE\.local' configure/CONFIG_SITE; then
        echo '-include $(TOP)/configure/CONFIG_SITE.local' >> configure/CONFIG_SITE
    fi
    cat > configure/CONFIG_SITE.local <<EOF
INSTALL_LOCATION=${EPICS_BASE}
OPT_CFLAGS_YES := \$(filter-out -g,\$(OPT_CFLAGS_YES))
OPT_CXXFLAGS_YES := \$(filter-out -g,\$(OPT_CXXFLAGS_YES))
EOF
}

# Usage: epics_filter_makefile DIR ...  (comments out top-level Makefile lines naming DIR)
epics_filter_makefile() {
    EPICS_FILTER_DIRS="$*" perl -i.bak -pe 'BEGIN { $r = join q(|), split q( ), $ENV{EPICS_FILTER_DIRS} } s/^(?=.*(?<![A-Za-z0-9])(?:$r)(?![A-Za-z0-9]))/#/ if $r' Makefile
    rm -f Makefile.bak
}

epics_run_make() {
    make -j"${CPU_COUNT:-1}"
}

epics_run_tests() {
    make -j"${CPU_COUNT:-1}" runtests
}

# Usage: epics_remove_static_libs NAME ...  (never use a wildcard: the host prefix holds other packages)
epics_remove_static_libs() {
    local name
    for name in "$@"; do
        rm -f "${EPICS_BASE}/lib/${EPICS_HOST_ARCH}/lib${name}.a"
    done
}

epics_fix_macos_install_names() {
    [[ "${target_platform:-}" == osx-* ]] || return 0
    local file dep
    while IFS= read -r -d '' file; do
        otool -h "${file}" > /dev/null 2>&1 || continue
        if [[ "${file}" == *.dylib ]]; then
            install_name_tool -id "@rpath/$(basename "${file}")" "${file}"
        fi
        otool -L "${file}" | awk 'NR > 1 { print $1 }' | while read -r dep; do
            if [[ "${dep}" == "${PREFIX}"/* ]]; then
                install_name_tool -change "${dep}" "@rpath/$(basename "${dep}")" "${file}"
            fi
        done
    done < <(find "${EPICS_BASE}/lib/${EPICS_HOST_ARCH}" "${EPICS_BASE}/bin/${EPICS_HOST_ARCH}" \
        -type f -newer "${EPICS_BUILD_MARKER}" \( -name '*.dylib' -o -perm -u+x \) -print0)
}
