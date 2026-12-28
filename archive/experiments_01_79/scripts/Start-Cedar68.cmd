@echo off
cd /d "%~dp0"
python -B lab.py --cedar68
if errorlevel 1 pause
