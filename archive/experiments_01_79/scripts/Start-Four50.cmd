@echo off
cd /d "%~dp0"
python -B lab.py --four50
if errorlevel 1 pause
