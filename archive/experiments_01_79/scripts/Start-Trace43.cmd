@echo off
cd /d "%~dp0"
python -B lab.py --trace43
if errorlevel 1 pause
