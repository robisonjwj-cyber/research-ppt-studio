@echo off
cd /d "%~dp0workbench"
py -3 -c "import pptx" >nul 2>&1
if errorlevel 1 (
  echo Install dependency with: py -3 -m pip install python-pptx
  pause
  exit /b 1
)
py -3 -B open_workbench.py
if errorlevel 1 pause
