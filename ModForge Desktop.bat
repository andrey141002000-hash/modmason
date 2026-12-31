@echo off
chcp 65001 >nul
title ModForge Studio (Desktop)
cd /d "%~dp0"
where pythonw.exe >nul 2>nul
if errorlevel 1 (
  echo [ModForge] pythonw not found. Install Python 3.10+ and enable "Add to PATH".
  pause
  exit /b 1
)
start "" pythonw.exe "%~dp0desktop.py"
exit /b 0
