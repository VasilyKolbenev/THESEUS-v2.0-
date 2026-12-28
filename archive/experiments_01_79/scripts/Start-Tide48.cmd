@echo off
cd /d "%~dp0"
python -B lab.py --tide48
if errorlevel 1 pause
