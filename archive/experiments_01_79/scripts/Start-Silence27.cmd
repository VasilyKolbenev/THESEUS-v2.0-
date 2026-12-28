@echo off
cd /d "%~dp0"
python -B lab.py --silence27
if errorlevel 1 pause
