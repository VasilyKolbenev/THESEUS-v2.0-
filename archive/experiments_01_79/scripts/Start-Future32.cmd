@echo off
cd /d "%~dp0"
python -B lab.py --future32
if errorlevel 1 pause
