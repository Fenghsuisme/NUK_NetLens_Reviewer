@echo off
chcp 65001 >nul
cd /d "%~dp0"
"%~dp0..\product_demo\.venv\Scripts\python.exe" expo.py preflight
pause
