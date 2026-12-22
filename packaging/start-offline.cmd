@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
py -3.12 -m ai00.desktop_fixture %*
exit /b %ERRORLEVEL%
