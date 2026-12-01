@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
title NetLens Demo Autopilot
rem  Computer drives the 4-minute demo; press Enter in the browser for each step.
rem  Run start_product_demo.bat first.
rem    run_autopilot_demo.bat           press Enter in the browser for each step (default)
rem    run_autopilot_demo.bat --auto    fully automatic
set PYTHONIOENCODING=utf-8
".venv\Scripts\python.exe" -u autopilot_demo.py %*
pause
