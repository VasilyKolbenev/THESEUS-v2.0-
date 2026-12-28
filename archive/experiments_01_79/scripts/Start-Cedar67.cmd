@echo off
cd /d "%~dp0"
python -B lab.py --cedar67
if errorlevel 1 pause
