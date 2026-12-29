@echo off
cd /d "%~dp0"
python -B -X utf8 nous6.py
if errorlevel 1 pause
