@echo off
cd /d "%~dp0"
python -B lab.py --cedar75
if errorlevel 1 pause
