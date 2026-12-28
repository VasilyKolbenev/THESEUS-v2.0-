@echo off
cd /d "%~dp0"
python -B lab.py --sieve64
if errorlevel 1 pause
