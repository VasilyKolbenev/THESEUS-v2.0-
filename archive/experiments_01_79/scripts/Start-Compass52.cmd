@echo off
cd /d "%~dp0"
python -B lab.py --compass52
if errorlevel 1 pause
