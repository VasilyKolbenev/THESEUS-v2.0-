@echo off
cd /d "%~dp0"
python -B lab.py --cedar69
if errorlevel 1 pause
