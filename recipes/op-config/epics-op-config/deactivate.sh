_epics_op_remove() {
    eval "_epics_op_value=\${$1:-}"
    _epics_op_value=$(printf '%s' ":${_epics_op_value}:" | sed -e "s|:$2:|:|g" -e 's|^:||' -e 's|:$||')
    if [ -n "${_epics_op_value}" ]; then
        export "$1=${_epics_op_value}"
    else
        unset "$1"
    fi
}
_epics_op_remove EPICS_DISPLAY_PATH "${CONDA_PREFIX}/share/epics/op/adl"
_epics_op_remove CAQTDM_DISPLAY_PATH "${CONDA_PREFIX}/share/epics/op/ui"
_epics_op_remove EDMDATAFILES "${CONDA_PREFIX}/share/epics/op/edl"
unset -f _epics_op_remove
unset _epics_op_value
