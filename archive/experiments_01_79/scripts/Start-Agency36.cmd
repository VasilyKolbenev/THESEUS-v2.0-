@echo off
cd /d "%~dp0"
python -B lab.py --agency36
if errorlevel 1 pause
