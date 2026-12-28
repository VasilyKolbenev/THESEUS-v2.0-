@echo off
cd /d "%~dp0"
python -B lab.py --govern20
if errorlevel 1 pause
