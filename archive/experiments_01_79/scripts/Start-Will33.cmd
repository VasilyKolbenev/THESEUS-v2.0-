@echo off
cd /d "%~dp0"
python -B lab.py --will33
if errorlevel 1 pause
