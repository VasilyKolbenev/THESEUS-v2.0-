@echo off
cd /d "%~dp0"
python -B lab.py --nodes21
if errorlevel 1 pause
