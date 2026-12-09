# Prepend the shared screen directories to display manager search paths.
_epics_op_prepend() {
    eval "_epics_op_value=\${$1:-}"
    case ":${_epics_op_value}:" in
        *":$2:"*) ;;
        *) export "$1=$2${_epics_op_value:+:${_epics_op_value}}" ;;
    esac
}
_epics_op_prepend EPICS_DISPLAY_PATH "${CONDA_PREFIX}/share/epics/op/adl"
_epics_op_prepend CAQTDM_DISPLAY_PATH "${CONDA_PREFIX}/share/epics/op/ui"
_epics_op_prepend EDMDATAFILES "${CONDA_PREFIX}/share/epics/op/edl"
unset -f _epics_op_prepend
unset _epics_op_value
