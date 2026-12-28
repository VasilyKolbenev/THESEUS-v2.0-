@echo off
cd /d "%~dp0"
python -B lab.py --terms35
if errorlevel 1 pause
