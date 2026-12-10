#!/bin/bash
set -euxo pipefail

# Overwrite RELEASE rather than adding RELEASE.local: `make install` copies RELEASE*
# into epics/configure, and only a file base already ships stays out of the package.
echo "EPICS_BASE=${EPICS_BASE}" > configure/RELEASE
cat > configure/CONFIG_SITE.local <<EOF
INSTALL_LOCATION=${EPICS_BASE}
OPT_CFLAGS_YES := \$(filter-out -g,\$(OPT_CFLAGS_YES))
OPT_CXXFLAGS_YES := \$(filter-out -g,\$(OPT_CXXFLAGS_YES))
EOF

make -j"${CPU_COUNT:-1}"
