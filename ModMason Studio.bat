@echo off
chcp 65001 >nul
title ModMason Studio
cd /d "%~dp0"
echo Starting ModMason Studio...
python app.py
pause
