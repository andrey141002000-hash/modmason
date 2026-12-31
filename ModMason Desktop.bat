@echo off
chcp 65001 >nul
title ModMason Studio (Desktop)
cd /d "%~dp0"
where pythonw.exe >nul 2>nul
if errorlevel 1 (
  echo [ModMason] pythonw not found. Install Python 3.10+ and enable "Add to PATH".
  pause
  exit /b 1
)
start "" pythonw.exe "%~dp0desktop.py"
exit /b 0
