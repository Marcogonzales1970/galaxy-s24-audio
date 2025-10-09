@echo off
chcp 65001 >nul
title Reproductor Definitivo 009 - Sin Bloqueos

echo.
echo ================================================================
echo    REPRODUCTOR DEFINITIVO 009 - SIN BLOQUEOS
echo ================================================================
echo.
echo Iniciando reproductor mejorado sin bloqueos...
echo.
echo Mejoras en esta version:
echo   * Solucionado: Bloqueos al detener reproduccion
echo   * Solucionado: Problemas al cambiar parametros
echo   * Mejorado: Control de hilos y estados
echo   * Mejorado: Limpieza automatica de recursos
echo   * Mantenido: Todas las funcionalidades del 008
echo.
echo ================================================================
echo.

cd /d "%~dp0"

python ReproductorDefinitivo009.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo ================================================================
    echo ERROR: No se pudo iniciar el reproductor 009
    echo ================================================================
    echo.
    echo Posibles soluciones:
    echo   1. Verificar que Python este instalado
    echo   2. Instalar dependencias: pip install pygame yt-dlp
    echo   3. Verificar que ffmpeg este en C:\ffmpeg\bin\ffmpeg.exe
    echo   4. Verificar que ReproductorDefinitivo009.py exista
    echo.
    echo Comando alternativo:
    echo   python ReproductorDefinitivo008.py
    echo.
    echo Presiona cualquier tecla para cerrar...
    pause >nul
) else (
    echo.
    echo Reproductor 009 cerrado correctamente.
    echo Presiona cualquier tecla para cerrar...
    pause >nul
)