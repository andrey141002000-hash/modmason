@echo off
chcp 65001 >nul
title ModForge Studio
cd /d "%~dp0"
echo Starting ModForge Studio...
python app.py
pause
