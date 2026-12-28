@echo off
cd /d "%~dp0"
python -B lab.py --helm63
if errorlevel 1 pause
