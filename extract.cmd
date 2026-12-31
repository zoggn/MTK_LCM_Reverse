@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (
    echo Drag an LK, Image, boot.img or linked ELF onto this file.
    pause
    exit /b 1
)
set "OUT=output_%RANDOM%_%RANDOM%"
py -3 lcmreverse.py "%~f1" --extract-all -o "%OUT%"
if errorlevel 1 (
    echo Check the messages above. Install dependencies with py -3 -m pip install -r requirements.txt
    pause
    exit /b 1
)
start "" "%OUT%\index.html"
