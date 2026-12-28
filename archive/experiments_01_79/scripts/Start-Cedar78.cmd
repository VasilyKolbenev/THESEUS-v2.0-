@echo off
cd /d "%~dp0"
python -B lab.py --cedar78
if errorlevel 1 pause
