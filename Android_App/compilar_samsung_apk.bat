@echo off
chcp 65001 >nul
title Compilar APK Samsung Galaxy

echo.
echo ================================================================
echo    COMPILADOR APK SAMSUNG GALAXY S24 ULTRA
echo ================================================================
echo.

echo [1/6] Verificando dependencias...

echo Verificando Java 8...
if exist "C:\Program Files\Eclipse Adoptium\jdk-8.0.462.8-hotspot\bin\java.exe" (
    echo ✅ Java 8 encontrado
    set "JAVA_HOME=C:\Program Files\Eclipse Adoptium\jdk-8.0.462.8-hotspot"
) else (
    echo ❌ Java 8 no encontrado
    echo Instala Java 8 primero
    pause
    exit /b 1
)

echo Verificando Android SDK...
set "ANDROID_HOME=%LOCALAPPDATA%\Android\Sdk"
set "ANDROID_SDK_ROOT=%ANDROID_HOME%"

if exist "%ANDROID_HOME%\platform-tools\adb.exe" (
    echo ✅ Android SDK encontrado
) else (
    echo ⚠️ Android SDK no encontrado en la ubicación estándar
    echo Ubicación esperada: %ANDROID_HOME%
)

echo.
echo [2/6] Configurando variables de entorno para esta sesión...
set "PATH=%JAVA_HOME%\bin;%ANDROID_HOME%\platform-tools;%ANDROID_HOME%\tools;%ANDROID_HOME%\tools\bin;%ANDROID_HOME%\cmdline-tools\latest\bin;%PATH%"

echo JAVA_HOME=%JAVA_HOME%
echo ANDROID_HOME=%ANDROID_HOME%

echo.
echo [3/6] Verificando versiones...
echo Java version:
"%JAVA_HOME%\bin\java" -version

echo.
echo [4/6] Limpiando compilación anterior...
if exist ".buildozer" rmdir /s /q ".buildozer"
if exist "bin" rmdir /s /q "bin"

echo.
echo [5/6] Iniciando compilación del APK Samsung Galaxy...
echo.
echo Usando archivo: buildozer_samsung.spec
echo Target: Samsung Galaxy S24 Ultra con soporte .dat
echo.

python -m buildozer android debug --profile=samsung

if %errorlevel% equ 0 (
    echo.
    echo ================================================================
    echo ✅ COMPILACIÓN EXITOSA
    echo ================================================================
    echo.
    echo APK generado en: bin\
    echo.
    echo Para instalar en Samsung Galaxy S24 Ultra:
    echo 1. Activa "Opciones de desarrollador"
    echo 2. Habilita "Depuración USB"
    echo 3. Conecta el dispositivo
    echo 4. Ejecuta: adb install bin\nombre_del_apk.apk
    echo.
    dir bin\*.apk
) else (
    echo.
    echo ================================================================
    echo ❌ ERROR EN LA COMPILACIÓN
    echo ================================================================
    echo.
    echo Revisa los errores arriba y verifica:
    echo 1. Android SDK está instalado completamente
    echo 2. Android API 31 está instalado
    echo 3. Build Tools 31.0.0 están instalados
    echo 4. Todas las licencias fueron aceptadas
    echo.
)

echo.
pause