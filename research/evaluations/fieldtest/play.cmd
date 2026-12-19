@echo off
python -B "%~dp0camp.py" --play %*
if errorlevel 1 pause
