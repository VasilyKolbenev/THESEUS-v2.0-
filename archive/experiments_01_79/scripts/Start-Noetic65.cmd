@echo off
cd /d "%~dp0"
python -B lab.py --noetic65
if errorlevel 1 pause
