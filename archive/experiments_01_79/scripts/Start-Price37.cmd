@echo off
cd /d "%~dp0"
python -B lab.py --price37
if errorlevel 1 pause
