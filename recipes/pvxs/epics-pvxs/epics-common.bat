@echo off
rem Shared build helpers for EPICS module recipes.
rem Master copy: templates/recipe/common/epics-common.bat (sync with `pixi run sync-common`).
rem Usage: call "%RECIPE_DIR%\epics-common.bat" COMMAND [ARGS...]
goto :%~1

:begin
rem An empty SCRIPTS avoids GNU make failures; Strawberry Perl warns about C.UTF-8.
set "SCRIPTS="
set "LC_ALL="
set "LANG="
set "EPICS_BASE_FWD=%EPICS_BASE:\=/%"
exit /b 0

:write_release
del /q configure\RELEASE*.local 2>nul
> configure\RELEASE echo EPICS_BASE=%EPICS_BASE_FWD%
:write_release_next
shift
if "%~1"=="" exit /b 0
>> configure\RELEASE echo %~1=%EPICS_BASE_FWD%
goto :write_release_next

:write_config_site
del /q configure\CONFIG_SITE*.local 2>nul
findstr /c:"configure/CONFIG_SITE.local" configure\CONFIG_SITE >nul
if errorlevel 1 echo -include $(TOP)/configure/CONFIG_SITE.local>> configure\CONFIG_SITE
> configure\CONFIG_SITE.local echo INSTALL_LOCATION=%EPICS_BASE_FWD%
exit /b 0

:filter_makefile
set "EPICS_FILTER_DIRS="
:filter_makefile_next
shift
if "%~1"=="" goto :filter_makefile_run
set "EPICS_FILTER_DIRS=%EPICS_FILTER_DIRS% %~1"
goto :filter_makefile_next
:filter_makefile_run
perl -i.bak -pe "BEGIN { $r = join q(|), split q( ), $ENV{EPICS_FILTER_DIRS} } s/^(?=.*(?<![A-Za-z0-9])(?:$r)(?![A-Za-z0-9]))/#/ if $r" Makefile
if errorlevel 1 exit /b 1
del /q Makefile.bak
exit /b 0

:run_make
make -j %CPU_COUNT%
if errorlevel 1 exit /b 1
exit /b 0

:run_tests
make -j %CPU_COUNT% runtests
if errorlevel 1 exit /b 1
exit /b 0
