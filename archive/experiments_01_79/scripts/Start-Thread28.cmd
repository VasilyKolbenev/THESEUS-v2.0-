@echo off
cd /d "%~dp0"
python -B lab.py --thread28
if errorlevel 1 pause
