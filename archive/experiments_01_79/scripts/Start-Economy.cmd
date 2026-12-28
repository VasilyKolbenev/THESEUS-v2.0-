@echo off
cd /d "%~dp0"
python -B lab.py --economy
if errorlevel 1 pause
