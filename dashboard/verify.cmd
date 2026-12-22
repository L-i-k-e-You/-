@echo off
setlocal
cd /d "%~dp0"
set "RUNTIME=C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt\dependencies\node"
set "NODE_PATH=%RUNTIME%\node_modules"
set "TEMP=%CD%\.tmp"
set "TMP=%TEMP%"
if not exist "%TEMP%" mkdir "%TEMP%"
set "NODE=%RUNTIME%\bin\node.exe"
if not exist "%NODE%" exit /b 2
"%NODE%" tests\check.cjs F6
if errorlevel 1 exit /b 1
"%NODE%" tests\zoom.cjs
if errorlevel 1 exit /b 1
"%NODE%" tests\gallery.cjs
if errorlevel 1 exit /b 1
"%NODE%" tests\index-check.cjs
exit /b %errorlevel%
