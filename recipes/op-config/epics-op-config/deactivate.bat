@echo off
call :remove EPICS_DISPLAY_PATH "%CONDA_PREFIX%\share\epics\op\adl"
call :remove CAQTDM_DISPLAY_PATH "%CONDA_PREFIX%\share\epics\op\ui"
call :remove EDMDATAFILES "%CONDA_PREFIX%\share\epics\op\edl"
set "_epics_op_value="
goto :eof

:remove
if not defined %~1 goto :eof
call set "_epics_op_value=%%%~1%%"
call set "_epics_op_value=%%_epics_op_value:%~2;=%%"
call set "_epics_op_value=%%_epics_op_value:%~2=%%"
set "%~1=%_epics_op_value%"
goto :eof
