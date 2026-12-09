@echo off
setlocal
title FiveLab OS - USB Creator
set "SCRIPT=%TEMP%\FiveLab-USB-Creator.ps1"
set "EXPECTED_GIT_BLOB_SHA1=4b1065c311d86ce4fb277bb8b675ba5eafbd9df2"
set "SCRIPT_URL=https://raw.githubusercontent.com/Mrexdev/fivelab-os/00255d7436c4f416afa040357e023592f9c64200/FiveLab-USB-Creator.ps1"

echo.
echo FiveLab OS - verification du programme
echo.

powershell.exe -NoLogo -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing -Uri '%SCRIPT_URL%' -OutFile '%SCRIPT%'; $p='%SCRIPT%'; $b=[IO.File]::ReadAllBytes($p); $prefix=[Text.Encoding]::ASCII.GetBytes(('blob {0}' -f $b.Length)+[char]0); $data=New-Object byte[] ($prefix.Length+$b.Length); [Buffer]::BlockCopy($prefix,0,$data,0,$prefix.Length); [Buffer]::BlockCopy($b,0,$data,$prefix.Length,$b.Length); $sha=[Security.Cryptography.SHA1]::Create(); $actual=([BitConverter]::ToString($sha.ComputeHash($data))).Replace('-','').ToLowerInvariant(); if ($actual -ne '%EXPECTED_GIT_BLOB_SHA1%') { Remove-Item -LiteralPath $p -Force; throw 'Empreinte invalide : script refuse.' }; Unblock-File -LiteralPath $p; exit 0 } catch { Write-Error $_; exit 1 }"
if errorlevel 1 (
  echo.
  echo Verification impossible : le programme FiveLab ne sera PAS execute.
  pause
  exit /b 1
)

echo Empreinte du script verifiee.
echo Lancement sans ExecutionPolicy Bypass...
powershell.exe -NoLogo -NoProfile -ExecutionPolicy RemoteSigned -File "%SCRIPT%"
if errorlevel 1 pause
endlocal
