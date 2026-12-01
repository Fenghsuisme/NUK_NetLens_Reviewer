@echo off
chcp 65001 >nul
cd /d "%~dp0"
"..\product_demo\.venv\Scripts\python.exe" render_video.py %*
echo.
pause
