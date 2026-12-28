@echo off
cd /d "%~dp0"
python -B lab.py --trace56
if errorlevel 1 pause
