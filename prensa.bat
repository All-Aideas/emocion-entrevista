@echo off
setlocal
cd /d "%~dp0"
set "EJECUTOR=python"
if exist ".venv\Scripts\python.exe" set "EJECUTOR=.venv\Scripts\python.exe"
"%EJECUTOR%" -c "import sys; print(sys.version.split()[0])" 2>nul
if errorlevel 1 (
  echo No encontre Python. Instala Python 3.12 de 64 bits o pedi a tu asistente que siga AGENTS.md.
  pause
  exit /b 1
)
"%EJECUTOR%" iniciar.py --check 2>nul
if "%ERRORLEVEL%"=="3" (
  echo Falta verificar el modelo de edad. Preparando la descarga oficial de 16 MB...
  "%EJECUTOR%" iniciar.py --preparar-edad
  if errorlevel 1 (
    echo Modo parcial. Imagen protegida, sin detectar posibles menores.
  )
  goto abrir
)
if errorlevel 1 (
  echo Hay requisitos pendientes. Mostrale el chequeo y AGENTS.md a tu asistente.
  pause
  exit /b 1
)
:abrir
"%EJECUTOR%" iniciar.py
if errorlevel 1 pause
