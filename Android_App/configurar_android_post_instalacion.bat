@echo off
chcp 65001 >nul
title Configuración Post-Instalación Android Studio

echo.
echo ================================================================
echo    CONFIGURACIÓN POST-INSTALACIÓN ANDROID STUDIO
echo ================================================================
echo.
echo Este script configura las variables de entorno después de
echo instalar Android Studio.
echo.

echo [1/5] Configurando JAVA_HOME...
setx JAVA_HOME "C:\Program Files\Eclipse Adoptium\jdk-8.0.462.8-hotspot"
echo JAVA_HOME configurado: C:\Program Files\Eclipse Adoptium\jdk-8.0.462.8-hotspot

echo.
echo [2/5] Configurando ANDROID_HOME...
set "ANDROID_SDK_ROOT=%LOCALAPPDATA%\Android\Sdk"
setx ANDROID_HOME "%ANDROID_SDK_ROOT%"
setx ANDROID_SDK_ROOT "%ANDROID_SDK_ROOT%"
echo ANDROID_HOME configurado: %ANDROID_SDK_ROOT%

echo.
echo [3/5] Actualizando PATH...
setx PATH "%PATH%;%ANDROID_SDK_ROOT%\platform-tools;%ANDROID_SDK_ROOT%\tools;%ANDROID_SDK_ROOT%\tools\bin;%ANDROID_SDK_ROOT%\cmdline-tools\latest\bin"

echo.
echo [4/5] Verificando instalación...
echo Verificando Java:
"C:\Program Files\Eclipse Adoptium\jdk-8.0.462.8-hotspot\bin\java" -version

echo.
echo [5/5] Información importante:
echo.
echo Después de instalar Android Studio:
echo 1. Abre Android Studio
echo 2. Ve a Tools > SDK Manager
echo 3. Instala Android API 31 (compileSdkVersion)
echo 4. Instala Build Tools 31.0.0
echo 5. Acepta todas las licencias
echo 6. Reinicia la terminal
echo.
echo Luego ejecuta: buildozer android debug
echo.

pause