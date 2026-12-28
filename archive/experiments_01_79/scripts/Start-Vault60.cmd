@echo off
cd /d "%~dp0"
python -B lab.py --vault60
if errorlevel 1 pause
