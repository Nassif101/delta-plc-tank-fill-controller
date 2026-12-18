@echo off
powershell -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0type-il.ps1" %*
pause
