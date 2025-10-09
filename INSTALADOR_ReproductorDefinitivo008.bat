@echo off
chcp 65001 >nul
title Instalador - Reproductor Definitivo 008

echo.
echo ================================================================
echo    INSTALADOR - REPRODUCTOR DEFINITIVO 008
echo ================================================================
echo.
echo Este script instalara las dependencias necesarias y creara
echo accesos directos para usar el reproductor facilmente.
echo.

cd /d "%~dp0"

echo [1/4] Verificando Python...
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python no esta instalado o no esta en PATH
    echo Por favor instala Python desde: https://python.org
    pause
    exit /b 1
)
echo Python detectado correctamente.

echo.
echo [2/4] Instalando dependencias de Python...
pip install pygame yt-dlp
if %ERRORLEVEL% neq 0 (
    echo ADVERTENCIA: Error instalando algunas dependencias
    echo Esto puede afectar el funcionamiento del reproductor
)

echo.
echo [3/4] Verificando ffmpeg...
if exist "C:\ffmpeg\bin\ffmpeg.exe" (
    echo ffmpeg encontrado en C:\ffmpeg\bin\ffmpeg.exe
) else (
    echo ADVERTENCIA: ffmpeg no encontrado en C:\ffmpeg\bin\ffmpeg.exe
    echo Para usar YouTube, descarga ffmpeg desde:
    echo https://ffmpeg.org/download.html
    echo Y extrae en C:\ffmpeg\
)

echo.
echo [4/4] Creando acceso directo en el escritorio...

set DESKTOP=%USERPROFILE%\Desktop
set SCRIPT_PATH=%~dp0EJECUTAR_ReproductorDefinitivo008.bat

powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\Reproductor 008.lnk'); $Shortcut.TargetPath = '%SCRIPT_PATH%'; $Shortcut.WorkingDirectory = '%~dp0'; $Shortcut.Description = 'Reproductor de Audio con Repeticiones para Aprendizaje'; $Shortcut.Save()"

echo.
echo ================================================================
echo                    INSTALACION COMPLETADA
echo ================================================================
echo.
echo Archivos creados:
echo   * Acceso directo en Escritorio: "Reproductor 008.lnk"
echo   * Launcher: EJECUTAR_ReproductorDefinitivo008.bat
echo   * Documentacion: Documentacion_ReproductorDefinitivo008.md
echo.
echo Para ejecutar el reproductor:
echo   1. Doble clic en el acceso directo del escritorio
echo   2. O ejecutar: EJECUTAR_ReproductorDefinitivo008.bat
echo   3. O directamente: python ReproductorDefinitivo008.py
echo.
echo Presiona cualquier tecla para finalizar...
pause >nul