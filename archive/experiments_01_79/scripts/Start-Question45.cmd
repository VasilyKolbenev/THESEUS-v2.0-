@echo off
cd /d "%~dp0"
python -B lab.py --question45
if errorlevel 1 pause
