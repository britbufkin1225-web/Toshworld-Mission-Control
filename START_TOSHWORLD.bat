@echo off
setlocal
title Toshworld Mission Control
cd /d "%~dp0"

echo.
echo  TOSHWORLD MISSION CONTROL
echo  =========================
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start.ps1"
set "exit_code=%errorlevel%"

if not "%exit_code%"=="0" (
  echo.
  echo Startup failed. Review the message above.
  pause
)

exit /b %exit_code%

