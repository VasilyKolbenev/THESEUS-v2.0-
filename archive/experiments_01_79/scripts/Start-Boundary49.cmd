@echo off
cd /d "%~dp0"
python -B lab.py --boundary49
if errorlevel 1 pause
