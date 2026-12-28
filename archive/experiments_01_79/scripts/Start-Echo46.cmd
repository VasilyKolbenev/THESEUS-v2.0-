@echo off
cd /d "%~dp0"
python -B lab.py --echo46
if errorlevel 1 pause
