#!/bin/bash
set -euxo pipefail
source "${RECIPE_DIR}/epics-common.sh"

epics_begin
epics_write_release
epics_write_config_site
# Module feature flags, e.g.: echo "WITH_FOO = YES" >> configure/CONFIG_SITE.local

epics_run_make
epics_run_tests
epics_remove_static_libs pvxs pvxsIoc
epics_fix_macos_install_names
