@echo off
call :prepend EPICS_DISPLAY_PATH "%CONDA_PREFIX%\share\epics\op\adl"
call :prepend CAQTDM_DISPLAY_PATH "%CONDA_PREFIX%\share\epics\op\ui"
call :prepend EDMDATAFILES "%CONDA_PREFIX%\share\epics\op\edl"
goto :eof

:prepend
if not defined %~1 goto :prepend_empty
call set "%~1=%~2;%%%~1%%"
goto :eof
:prepend_empty
set "%~1=%~2"
goto :eof
