@echo off
cd /d "%~dp0"
python -B lab.py --echo61
if errorlevel 1 pause
