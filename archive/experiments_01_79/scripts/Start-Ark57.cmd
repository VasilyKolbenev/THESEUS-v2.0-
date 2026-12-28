@echo off
cd /d "%~dp0"
python -B lab.py --ark57
if errorlevel 1 pause
