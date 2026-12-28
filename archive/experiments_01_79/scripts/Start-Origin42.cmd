@echo off
cd /d "%~dp0"
python -B lab.py --origin42
if errorlevel 1 pause
