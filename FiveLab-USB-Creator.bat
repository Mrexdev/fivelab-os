@echo off
setlocal
title FiveLab OS - USB Creator
set "SCRIPT=%TEMP%\FiveLab-USB-Creator.ps1"
echo Telechargement du lanceur FiveLab OS...
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/Mrexdev/fivelab-os/main/FiveLab-USB-Creator.ps1' -OutFile '%SCRIPT%'"
if errorlevel 1 (
  echo Impossible de telecharger le programme FiveLab.
  pause
  exit /b 1
)
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%"
if errorlevel 1 pause
endlocal
