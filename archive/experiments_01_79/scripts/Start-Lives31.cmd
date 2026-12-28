@echo off
cd /d "%~dp0"
python -B lab.py --lives31
if errorlevel 1 pause
