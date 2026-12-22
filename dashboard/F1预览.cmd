@echo off
cd /d "%~dp0"
node preview.mjs --f1
if errorlevel 1 pause
