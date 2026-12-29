@echo off
setlocal
cd /d "%~dp0"
set "P=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if not exist "%P%" set "P=python"
if defined TECHRADAR_MODEL (
  "%P%" radar.py --model "%TECHRADAR_MODEL%"
) else (
  "%P%" radar.py
)
if errorlevel 1 (
  echo Refresh failed. Please check Python and network.
  pause
  exit /b 1
)
start "" "%~dp0daily\index.html"
