@echo off
chcp 65001 >nul
cd /d "%~dp0"
title NetLens 現場掃描
"%~dp0..\product_demo\.venv\Scripts\python.exe" booth_menu.py
