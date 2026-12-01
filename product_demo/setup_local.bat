@echo off
setlocal
cd /d "%~dp0"
title NetLens Product Demo - Setup
echo Creating local virtual environment in product_demo\.venv ...

where py >nul 2>nul
if not errorlevel 1 (
  py -3 -m venv .venv
) else (
  python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
  echo ERROR: Could not create .venv. Install Python 3.10+ first.
  goto ended
)

".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements-local.txt
if errorlevel 1 (
  echo ERROR: Package installation failed. Read the message above.
  goto ended
)

echo.
echo Setup complete. Run start_product_demo.bat to launch the demo.

:ended
pause
