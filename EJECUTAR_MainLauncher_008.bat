@echo off
chcp 65001 >nul
title Centro de Control - Reproductor Definitivo 008

echo.
echo ================================================================
echo    CENTRO DE CONTROL - REPRODUCTOR DEFINITIVO 008
echo ================================================================
echo.
echo Iniciando centro de control del sistema...
echo.
echo Funcionalidades del centro:
echo   * Lanzador del Reproductor 008
echo   * Verificacion automatica del sistema
echo   * Instalacion de dependencias
echo   * Utilidades complementarias
echo   * Estado en tiempo real
echo.
echo ================================================================
echo.

cd /d "%~dp0"

python MainLauncher_008.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo ================================================================
    echo ERROR: No se pudo iniciar el centro de control
    echo ================================================================
    echo.
    echo Posibles soluciones:
    echo   1. Verificar que Python este instalado
    echo   2. Verificar que MainLauncher_008.py exista
    echo   3. Instalar dependencias basicas
    echo.
    echo Comando alternativo:
    echo   python ReproductorDefinitivo008.py
    echo.
    echo Presiona cualquier tecla para cerrar...
    pause >nul
) else (
    echo.
    echo Centro de control cerrado correctamente.
    echo Presiona cualquier tecla para cerrar...
    pause >nul
)