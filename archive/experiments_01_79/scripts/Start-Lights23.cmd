@echo off
cd /d "%~dp0"
python -B lab.py --lights23
if errorlevel 1 pause
