@echo off
chcp 65001 >nul
title Compilar APK con Python-for-Android

echo.
echo ================================================================
echo    COMPILADOR APK CON PYTHON-FOR-ANDROID (P4A)
echo ================================================================
echo.
echo Este script compila el APK usando python-for-android directamente
echo ya que buildozer tiene limitaciones en Windows.
echo.

echo [1/5] Configurando variables de entorno...
set "JAVA_HOME=C:\Program Files\Eclipse Adoptium\jdk-8.0.462.8-hotspot"
set "ANDROID_HOME=C:\Users\MARCO\AppData\Local\Android\Sdk"
set "ANDROID_SDK_ROOT=%ANDROID_HOME%"
set "PATH=%JAVA_HOME%\bin;%ANDROID_HOME%\platform-tools;%ANDROID_HOME%\tools;%ANDROID_HOME%\build-tools\31.0.0;%PATH%"

echo JAVA_HOME=%JAVA_HOME%
echo ANDROID_HOME=%ANDROID_HOME%

echo.
echo [2/5] Verificando dependencias...
echo Verificando Java:
"%JAVA_HOME%\bin\java" -version
if %errorlevel% neq 0 (
    echo ❌ Java no encontrado
    pause
    exit /b 1
)

echo.
echo Verificando Android SDK:
if exist "%ANDROID_HOME%\platforms\android-31" (
    echo ✅ Android SDK Platform 31 encontrado
) else (
    echo ⚠️ Android SDK Platform 31 no encontrado
    echo Ve a Android Studio > SDK Manager e instala Android 12 (API 31)
    pause
    exit /b 1
)

echo.
echo [3/5] Limpiando compilación anterior...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo.
echo [4/5] Compilando con python-for-android...
echo.
echo Esto puede tardar varios minutos en la primera ejecución...

REM Crear distribución
python -m pythonforandroid.toolchain create ^
    --name reproductorsamsung ^
    --package org.samsungaudio.reproductorsamsung ^
    --version 1.0 ^
    --bootstrap sdl2 ^
    --requirements python3,kivy,plyer ^
    --arch arm64-v8a ^
    --private . ^
    --permission INTERNET ^
    --permission WRITE_EXTERNAL_STORAGE ^
    --permission READ_EXTERNAL_STORAGE ^
    --permission RECORD_AUDIO ^
    --permission MODIFY_AUDIO_SETTINGS ^
    --orientation portrait

if %errorlevel% equ 0 (
    echo.
    echo ================================================================
    echo ✅ COMPILACIÓN EXITOSA
    echo ================================================================
    echo.
    echo APK generado. Buscando archivo...
    for /r %%f in (*.apk) do (
        echo APK encontrado: %%f
        copy "%%f" "reproductorsamsung.apk"
    )

    if exist "reproductorsamsung.apk" (
        echo.
        echo ✅ APK copiado como: reproductorsamsung.apk
        echo.
        echo Para instalar en Samsung Galaxy S24 Ultra:
        echo 1. Habilita Depuración USB en tu Samsung
        echo 2. Conecta el dispositivo
        echo 3. Ejecuta: adb install reproductorsamsung.apk
        echo.
    )
) else (
    echo.
    echo ================================================================
    echo ❌ ERROR EN LA COMPILACIÓN
    echo ================================================================
    echo.
    echo Posibles soluciones:
    echo 1. Instalar Android SDK Platform 31 en Android Studio
    echo 2. Instalar Build Tools 31.0.0
    echo 3. Aceptar todas las licencias de Android SDK
    echo 4. Verificar que Java 8 esté correctamente instalado
    echo.
)

echo.
pause