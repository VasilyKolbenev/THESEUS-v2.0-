@echo off
cd /d "%~dp0"
python -B lab.py --method39
if errorlevel 1 pause
