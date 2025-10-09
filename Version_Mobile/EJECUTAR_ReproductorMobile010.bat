@echo off
chcp 65001 >nul
title Reproductor Mobile 010 - Versión Móvil

echo.
echo ================================================================
echo    REPRODUCTOR MOBILE 010 - VERSIÓN MÓVIL
echo ================================================================
echo.
echo Iniciando reproductor móvil con interfaz táctil...
echo.
echo Características de la versión móvil:
echo   * Interfaz optimizada para dispositivos móviles
echo   * Botones grandes para control táctil
echo   * Navegación por pestañas organizada
echo   * Controles +-/- para ajustes fáciles
echo   * Todas las funcionalidades del 010
echo   * YouTube + archivos locales WAV
echo   * Control completo de velocidades
echo   * Reinicio completo de estados
echo.
echo ================================================================
echo.

cd /d "%~dp0"

python ReproductorMobile010.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo ================================================================
    echo ERROR: No se pudo iniciar el reproductor móvil 010
    echo ================================================================
    echo.
    echo Posibles soluciones:
    echo   1. Verificar que Python esté instalado
    echo   2. Instalar dependencias: pip install pygame yt-dlp
    echo   3. Verificar que ffmpeg esté en C:\ffmpeg\bin\ffmpeg.exe
    echo   4. Verificar que ReproductorMobile010.py exista
    echo.
    echo Comando alternativo:
    echo   python ReproductorMobile010.py
    echo.
    echo Presiona cualquier tecla para cerrar...
    pause >nul
) else (
    echo.
    echo Reproductor Mobile 010 cerrado correctamente.
    echo Presiona cualquier tecla para cerrar...
    pause >nul
)