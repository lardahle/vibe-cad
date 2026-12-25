@echo off
rem Double-click to set up vibe-cad on Windows. Options are passed to setup.ps1,
rem for example:  setup.cmd -Printer X1C
setlocal
if not exist "%~dp0setup.ps1" (
  echo setup.ps1 is not next to this file.
  echo If you opened this from inside a zip, choose "Extract All" first, then run it from the extracted folder.
  pause
  exit /b 1
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1" %*
set "result=%ERRORLEVEL%"
echo.
if not defined VIBECAD_NO_PAUSE pause
exit /b %result%
