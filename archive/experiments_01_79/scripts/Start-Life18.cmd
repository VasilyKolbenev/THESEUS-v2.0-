@echo off
cd /d "%~dp0"
python -B lab.py --life18
if errorlevel 1 pause
