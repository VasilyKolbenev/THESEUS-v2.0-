@echo off
cd /d "%~dp0"
python -B lab.py --motive29
if errorlevel 1 pause
