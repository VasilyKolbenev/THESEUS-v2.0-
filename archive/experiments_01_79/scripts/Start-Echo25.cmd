@echo off
cd /d "%~dp0"
python -B lab.py --echo25
if errorlevel 1 pause
