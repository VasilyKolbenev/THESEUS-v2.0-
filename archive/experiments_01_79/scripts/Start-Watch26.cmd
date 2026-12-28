@echo off
cd /d "%~dp0"
python -B lab.py --watch26
if errorlevel 1 pause
