@echo off
setlocal
cd /d "%~dp0"
title NetLens Product Demo
echo Starting NetLens product demo (local scanner, no network needed)...
echo Keep this window open while using the demo.
echo.

if not exist ".venv\Scripts\python.exe" (
  echo Local environment not found. Run setup_local.bat first.
  goto ended
)

rem  Demo shop site (attack / repair showcase) in its own window: http://127.0.0.1:8770/
start "NetLens Shop Demo" ".venv\Scripts\python.exe" -u shop_site\shop_server.py

rem  Pass --reset-demo to clear scan history and billing before going on stage:
rem    start_product_demo.bat --reset-demo
".venv\Scripts\python.exe" -u server.py --port 8766 %*

:ended
echo.
echo NetLens stopped or failed to start. Read the message above.
pause
