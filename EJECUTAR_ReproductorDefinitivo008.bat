@echo off
chcp 65001 >nul
title Reproductor Definitivo 008 - Iniciando...

echo.
echo ================================================
echo    REPRODUCTOR DEFINITIVO 008 - LAUNCHER
echo ================================================
echo.
echo Iniciando reproductor de audio para aprendizaje...
echo.
echo Funcionalidades:
echo   * Repeticiones automaticas por segmentos
echo   * Descarga de YouTube integrada
echo   * Control de velocidades independientes
echo   * Organizacion automatica de archivos
echo   * Informacion de tiempo completa
echo.
echo ================================================
echo.

cd /d "%~dp0"

python ReproductorDefinitivo008.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo ================================================
    echo ERROR: No se pudo iniciar el reproductor
    echo ================================================
    echo.
    echo Posibles soluciones:
    echo   1. Verificar que Python este instalado
    echo   2. Instalar dependencias: pip install pygame yt-dlp
    echo   3. Verificar que ffmpeg este en C:\ffmpeg\bin\ffmpeg.exe
    echo.
    echo Presiona cualquier tecla para cerrar...
    pause >nul
) else (
    echo.
    echo Reproductor cerrado correctamente.
    echo Presiona cualquier tecla para cerrar...
    pause >nul
)