@echo off
chcp 65001 >nul
title Reproductor Definitivo 010 - Reinicio Completo

echo.
echo ================================================================
echo    REPRODUCTOR DEFINITIVO 010 - REINICIO COMPLETO
echo ================================================================
echo.
echo Iniciando reproductor con reinicio completo de estados...
echo.
echo Nuevas funcionalidades en esta version:
echo   * SOLUCIONADO: Reinicio completo al detener
echo   * SOLUCIONADO: Limpieza total de memoria y procesos
echo   * NUEVO: Boton REINICIAR TODO (estados en cero)
echo   * MEJORADO: Boton PAUSAR/CONTINUAR independiente
echo   * Permite cargar nuevos archivos despues de detener
echo   * Permite aplicar nuevos parametros sin problemas
echo   * Control total de estados y memoria
echo.
echo ================================================================
echo.

cd /d "%~dp0"

python ReproductorDefinitivo010.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo ================================================================
    echo ERROR: No se pudo iniciar el reproductor 010
    echo ================================================================
    echo.
    echo Posibles soluciones:
    echo   1. Verificar que Python este instalado
    echo   2. Instalar dependencias: pip install pygame yt-dlp
    echo   3. Verificar que ffmpeg este en C:\ffmpeg\bin\ffmpeg.exe
    echo   4. Verificar que ReproductorDefinitivo010.py exista
    echo.
    echo Comandos alternativos:
    echo   python ReproductorDefinitivo009.py
    echo   python ReproductorDefinitivo008.py
    echo.
    echo Presiona cualquier tecla para cerrar...
    pause >nul
) else (
    echo.
    echo Reproductor 010 cerrado correctamente.
    echo Presiona cualquier tecla para cerrar...
    pause >nul
)