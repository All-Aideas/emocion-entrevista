@echo off
rem Abre Voz y texto en una entrevista en Chrome desde esta computadora. No publica nada.
cd /d "%~dp0docs"
set PY=
where py >nul 2>nul && set PY=py
if not defined PY where python >nul 2>nul && set PY=python
if not defined PY (echo [ERROR] No encontre Python en esta computadora. & pause & exit /b 1)
echo [INICIO] servidor en http://localhost:8765
start "" cmd /c "timeout /t 2 >nul & start chrome http://localhost:8765/ || start http://localhost:8765/"
echo Deja esta ventana abierta mientras usas la pagina.
%PY% -m http.server 8765 --bind 127.0.0.1
echo El servidor se cerro.
pause
