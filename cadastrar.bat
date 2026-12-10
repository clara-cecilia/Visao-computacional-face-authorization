@echo off
setlocal
cd /d "%~dp0"
set "CADASTRO_PY=.venv\Scripts\python.exe"
"%CADASTRO_PY%" -c "import cv2, mediapipe as mp; assert hasattr(mp, 'solutions')" >nul 2>&1
if errorlevel 1 set "CADASTRO_PY=%LOCALAPPDATA%\venv-cadastro-facial\Scripts\python.exe"
if not exist "%CADASTRO_PY%" (
    echo Execute instalar.bat para instalar as dependencias do cadastro.
    pause
    exit /b 1
)
"%CADASTRO_PY%" cadastrar.py
if errorlevel 1 pause
