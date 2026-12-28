@echo off
cd /d "%~dp0"
python -B lab.py --identity30
if errorlevel 1 pause
