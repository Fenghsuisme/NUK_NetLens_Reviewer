@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not defined CINEMA_SPEED set CINEMA_SPEED=1
"..\product_demo\.venv\Scripts\python.exe" auto_demo.py %*
echo.
pause
