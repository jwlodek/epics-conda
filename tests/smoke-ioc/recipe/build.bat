@echo on
rem An empty SCRIPTS avoids GNU make failures; Strawberry Perl warns about C.UTF-8.
set "SCRIPTS="
set "LC_ALL="
set "LANG="
set "EPICS_BASE_FWD=%EPICS_BASE:\=/%"

rem Overwrite RELEASE rather than adding RELEASE.local; see build.sh.
> configure\RELEASE echo EPICS_BASE=%EPICS_BASE_FWD%
> configure\CONFIG_SITE.local echo INSTALL_LOCATION=%EPICS_BASE_FWD%

make -j %CPU_COUNT%
if errorlevel 1 exit /b 1
