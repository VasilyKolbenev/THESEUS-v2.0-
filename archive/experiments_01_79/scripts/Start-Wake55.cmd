@echo off
cd /d "%~dp0"
python -B lab.py --wake55
if errorlevel 1 pause
