@echo off
cd /d "%~dp0"
python -B lab.py --revise34
if errorlevel 1 pause
