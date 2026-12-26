@echo off
rem Publica la carpeta docs en https://emocion-entrevista.web.app
cd /d "%~dp0"
echo [INICIO] publicar en Firebase
set FB=
where firebase >nul 2>nul && set FB=firebase
if not defined FB where npx >nul 2>nul && set FB=npx -y firebase-tools
if not defined FB (echo [ROTO] Falta Node.js en esta computadora. & pause & exit /b 1)
call %FB% login
if errorlevel 1 (echo [ROTO] No se inicio sesion en Firebase. & pause & exit /b 1)
call %FB% deploy --only hosting --project emocion-entrevista
if errorlevel 1 (echo [ROTO] No se publico. & pause & exit /b 1)
echo [OK] Publicado: https://emocion-entrevista.web.app
start "" https://emocion-entrevista.web.app
pause
