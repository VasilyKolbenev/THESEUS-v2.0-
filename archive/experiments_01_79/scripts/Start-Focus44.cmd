@echo off
cd /d "%~dp0"
python -B lab.py --focus44
if errorlevel 1 pause
