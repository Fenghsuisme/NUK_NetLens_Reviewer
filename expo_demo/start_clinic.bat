@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在啟動杏安診所示範網站（PHP 8.1 @ WSL）...
"%~dp0..\product_demo\.venv\Scripts\python.exe" expo.py serve
