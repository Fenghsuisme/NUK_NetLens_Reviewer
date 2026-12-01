@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 杏安診所 · 攤位導引 demo
"%~dp0..\product_demo\.venv\Scripts\python.exe" clinic_demo.py
