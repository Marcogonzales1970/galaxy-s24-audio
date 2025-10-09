@echo off
chcp 65001 >nul
title Instalar Dependencias para App Android

echo.
echo ================================================================
echo    INSTALADOR DE DEPENDENCIAS PARA APP ANDROID
echo ================================================================
echo.
echo Este script instalará todas las dependencias necesarias para
echo compilar la aplicación Android del Reproductor Audio.
echo.
echo Dependencias a instalar:
echo   * Kivy (Framework GUI para Python)
echo   * Buildozer (Compilador para Android)
echo   * Plyer (Acceso a características del dispositivo)
echo   * Cython (Compilador Python-C)
echo.
echo IMPORTANTE: Necesitas tener instalado:
echo   * Python 3.8 o superior
echo   * Git
echo   * Android SDK (Android Studio)
echo   * Java 8 (OpenJDK)
echo.
echo ================================================================
echo.

pause

echo Instalando dependencias de Python...
echo.

echo [1/6] Actualizando pip...
python -m pip install --upgrade pip

echo.
echo [2/6] Instalando Kivy...
pip install kivy[base]==2.1.0

echo.
echo [3/6] Instalando KivyMD...
pip install kivymd

echo.
echo [4/6] Instalando Buildozer...
pip install buildozer

echo.
echo [5/6] Instalando Plyer...
pip install plyer

echo.
echo [6/6] Instalando Cython...
pip install cython

echo.
echo ================================================================
echo INSTALACIÓN COMPLETADA
echo ================================================================
echo.
echo Próximos pasos para compilar la app Android:
echo.
echo 1. Configurar Android SDK y herramientas:
echo    - Instalar Android Studio
echo    - Configurar ANDROID_HOME en variables de entorno
echo    - Instalar SDK Build Tools y Platform Tools
echo.
echo 2. Configurar Java:
echo    - Instalar OpenJDK 8
echo    - Configurar JAVA_HOME en variables de entorno
echo.
echo 3. Compilar la aplicación:
echo    - Abrir terminal en la carpeta Android_App
echo    - Ejecutar: buildozer android debug
echo.
echo 4. Instalar en dispositivo:
echo    - Conectar dispositivo Android con USB debugging
echo    - Ejecutar: buildozer android deploy run
echo.
echo ================================================================
echo.
echo ¿Quieres probar la aplicación en modo desktop primero? (s/n)
set /p respuesta=

if /i "%respuesta%"=="s" (
    echo.
    echo Ejecutando aplicación en modo desktop...
    python main.py
) else (
    echo.
    echo Para compilar para Android, sigue los pasos anteriores.
    echo.
)

echo.
echo Presiona cualquier tecla para cerrar...
pause >nul