@echo off
setlocal
if "%~1"=="" (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-ColladoVillalba.ps1"
) else (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-ColladoVillalba.ps1" -UserFolder "%~1"
)
set "rc=%errorlevel%"
if not "%rc%"=="0" echo Error de instalacion. Revisa el mensaje anterior.
pause
exit /b %rc%
