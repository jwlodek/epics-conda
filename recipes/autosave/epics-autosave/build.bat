@echo on
set "COMMON=%RECIPE_DIR%\epics-common.bat"

call "%COMMON%" begin
call "%COMMON%" write_release
if errorlevel 1 exit /b 1
call "%COMMON%" write_config_site
if errorlevel 1 exit /b 1
rem Module feature flags, e.g.: echo WITH_FOO = YES>> configure\CONFIG_SITE.local

call "%COMMON%" run_make
if errorlevel 1 exit /b 1
call "%COMMON%" run_tests
if errorlevel 1 exit /b 1
