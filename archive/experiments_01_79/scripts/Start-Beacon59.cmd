@echo off
cd /d "%~dp0"
python -B lab.py --beacon59
if errorlevel 1 pause
