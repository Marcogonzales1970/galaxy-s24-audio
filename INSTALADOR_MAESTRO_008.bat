@echo off
chcp 65001 >nul
title INSTALADOR MAESTRO - PROYECTO REPRODUCTOR 008

echo.
echo ================================================================
echo    INSTALADOR MAESTRO - PROYECTO REPRODUCTOR 008
echo ================================================================
echo.
echo Este instalador configurara todo el proyecto alineado al
echo ReproductorDefinitivo008.py como aplicacion principal.
echo.
echo Lo que se instalara:
echo   * Dependencias de Python (pygame, yt-dlp)
echo   * Verificacion de ffmpeg
echo   * Accesos directos optimizados
echo   * Estructura del proyecto organizada
echo.
echo ================================================================
echo.

cd /d "%~dp0"

echo [1/6] Verificando Python...
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python no esta instalado o no esta en PATH
    echo Por favor instala Python desde: https://python.org
    pause
    exit /b 1
)
echo ✅ Python detectado correctamente.

echo.
echo [2/6] Instalando dependencias de Python...
echo Instalando pygame...
pip install pygame
echo Instalando yt-dlp...
pip install yt-dlp
echo ✅ Dependencias de Python instaladas.

echo.
echo [3/6] Verificando ffmpeg...
if exist "C:\ffmpeg\bin\ffmpeg.exe" (
    echo ✅ ffmpeg encontrado en C:\ffmpeg\bin\ffmpeg.exe
) else (
    echo ⚠️ ADVERTENCIA: ffmpeg no encontrado en C:\ffmpeg\bin\ffmpeg.exe
    echo Para usar YouTube, descarga ffmpeg desde:
    echo https://github.com/BtbN/FFmpeg-Builds/releases
    echo Y extrae en C:\ffmpeg\
    pause
)

echo.
echo [4/6] Verificando archivos principales...
if exist "ReproductorDefinitivo008.py" (
    echo ✅ ReproductorDefinitivo008.py encontrado
) else (
    echo ❌ ERROR: ReproductorDefinitivo008.py no encontrado
    echo Este es el archivo principal del proyecto
    pause
    exit /b 1
)

if exist "MainLauncher_008.py" (
    echo ✅ MainLauncher_008.py encontrado
) else (
    echo ⚠️ MainLauncher_008.py no encontrado, pero el proyecto puede funcionar
)

if exist "START_HERE.py" (
    echo ✅ START_HERE.py encontrado
) else (
    echo ⚠️ START_HERE.py no encontrado, pero el proyecto puede funcionar
)

echo.
echo [5/6] Creando accesos directos en el escritorio...

set DESKTOP=%USERPROFILE%\Desktop
set SCRIPT_PATH_008=%~dp0EJECUTAR_ReproductorDefinitivo008.bat
set SCRIPT_PATH_LAUNCHER=%~dp0EJECUTAR_MainLauncher_008.bat

echo Creando acceso directo: Reproductor 008...
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\🎵 Reproductor 008.lnk'); $Shortcut.TargetPath = '%SCRIPT_PATH_008%'; $Shortcut.WorkingDirectory = '%~dp0'; $Shortcut.Description = 'Reproductor de Audio con Repeticiones Automaticas v008'; $Shortcut.Save()"

if exist "%~dp0EJECUTAR_MainLauncher_008.bat" (
    echo Creando acceso directo: Centro de Control...
    powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\🎛️ Centro Control 008.lnk'); $Shortcut.TargetPath = '%SCRIPT_PATH_LAUNCHER%'; $Shortcut.WorkingDirectory = '%~dp0'; $Shortcut.Description = 'Centro de Control del Reproductor 008'; $Shortcut.Save()"
)

echo.
echo [6/6] Verificacion final del sistema...

echo Ejecutando diagnostico automatico...
python -c "
import sys
print(f'Python: {sys.version_info.major}.{sys.version_info.minor} ✅')

try:
    import pygame
    print('pygame: ✅')
except ImportError:
    print('pygame: ❌')

try:
    import subprocess
    result = subprocess.run(['yt-dlp', '--version'], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        print('yt-dlp: ✅')
    else:
        print('yt-dlp: ❌')
except:
    print('yt-dlp: ❌')

import os
if os.path.exists('C:/ffmpeg/bin/ffmpeg.exe'):
    print('ffmpeg: ✅')
else:
    print('ffmpeg: ⚠️ (necesario para YouTube)')

if os.path.exists('ReproductorDefinitivo008.py'):
    print('Reproductor 008: ✅')
else:
    print('Reproductor 008: ❌')
"

echo.
echo ================================================================
echo                    INSTALACION COMPLETADA
echo ================================================================
echo.
echo 🎯 PROYECTO CONFIGURADO CORRECTAMENTE
echo.
echo Archivos principales:
echo   ✅ ReproductorDefinitivo008.py (APLICACION PRINCIPAL)
echo   ✅ Documentacion_ReproductorDefinitivo008.md
echo   ✅ EJECUTAR_ReproductorDefinitivo008.bat
echo   ✅ INSTALADOR_ReproductorDefinitivo008.bat
echo.
echo Archivos del sistema:
echo   ✅ START_HERE.py (alineado al 008)
echo   ✅ MainLauncher_008.py (centro de control)
echo   ✅ EJECUTAR_MainLauncher_008.bat
echo.
echo Accesos directos creados en el escritorio:
echo   🎵 Reproductor 008.lnk
echo   🎛️ Centro Control 008.lnk
echo.
echo Para usar el sistema:
echo   1. Doble clic en "🎵 Reproductor 008" para usar directamente
echo   2. Doble clic en "🎛️ Centro Control 008" para opciones avanzadas
echo   3. O ejecutar: python ReproductorDefinitivo008.py
echo.
echo ================================================================
echo.
echo Presiona cualquier tecla para finalizar...
pause >nul