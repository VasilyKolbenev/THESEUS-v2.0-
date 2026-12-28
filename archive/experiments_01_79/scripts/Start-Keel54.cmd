@echo off
cd /d "%~dp0"
python -B lab.py --keel54
if errorlevel 1 pause
