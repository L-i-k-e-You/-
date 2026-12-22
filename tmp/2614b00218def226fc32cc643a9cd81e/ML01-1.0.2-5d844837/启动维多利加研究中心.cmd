@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set "TEMP=%CD%\tmp"
set "TMP=%TEMP%"
"runtime\venv\Scripts\python.exe" -I -B "backend\launcher.py"
if errorlevel 1 (
  pause
  exit /b 1
)
exit /b 0
