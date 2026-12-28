@echo off
cd /d "%~dp0"
python -B lab.py --seat22
if errorlevel 1 pause
