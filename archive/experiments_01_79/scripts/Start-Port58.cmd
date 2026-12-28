@echo off
cd /d "%~dp0"
python -B lab.py --port58
if errorlevel 1 pause
