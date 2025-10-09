@echo off
chcp 65001 >nul
title Compilar App Android - Reproductor Audio

echo.
echo ================================================================
echo    COMPILAR APLICACIÓN ANDROID - REPRODUCTOR AUDIO
echo ================================================================
echo.
echo Este script compilará la aplicación Android usando Buildozer.
echo.
echo Proceso de compilación:
echo   1. Verificar dependencias
echo   2. Limpiar compilación anterior (opcional)
echo   3. Compilar APK debug/release
echo   4. Generar archivo APK listo para instalar
echo.
echo IMPORTANTE: Asegúrate de tener configurado:
echo   * Android SDK (ANDROID_HOME)
echo   * Java 8 (JAVA_HOME)
echo   * Todas las dependencias instaladas
echo.
echo ================================================================
echo.

cd /d "%~dp0"

echo Verificando archivos necesarios...
if not exist "main.py" (
    echo ERROR: No se encuentra main.py
    echo Asegúrate de estar en la carpeta Android_App
    pause
    exit /b 1
)

if not exist "buildozer.spec" (
    echo ERROR: No se encuentra buildozer.spec
    pause
    exit /b 1
)

echo ✅ Archivos encontrados correctamente.
echo.

echo ¿Qué tipo de compilación deseas?
echo [1] Debug (para pruebas, más rápido)
echo [2] Release (para distribución, firmado)
echo [3] Limpiar y recompilar desde cero
echo [4] Solo instalar en dispositivo conectado
echo.
set /p opcion="Selecciona una opción (1-4): "

if "%opcion%"=="1" goto debug
if "%opcion%"=="2" goto release
if "%opcion%"=="3" goto clean
if "%opcion%"=="4" goto deploy
goto invalid

:debug
echo.
echo ================================================================
echo COMPILANDO VERSIÓN DEBUG
echo ================================================================
echo.
echo Esto puede tardar 15-30 minutos en la primera compilación...
echo.
buildozer android debug
goto end

:release
echo.
echo ================================================================
echo COMPILANDO VERSIÓN RELEASE
echo ================================================================
echo.
echo Generando versión firmada para distribución...
echo.
buildozer android release
goto end

:clean
echo.
echo ================================================================
echo LIMPIANDO Y RECOMPILANDO
echo ================================================================
echo.
echo Eliminando compilación anterior...
buildozer android clean
echo.
echo Recompilando desde cero...
buildozer android debug
goto end

:deploy
echo.
echo ================================================================
echo INSTALANDO EN DISPOSITIVO
echo ================================================================
echo.
echo Asegúrate de tener el dispositivo conectado con USB debugging...
echo.
buildozer android deploy run
goto end

:invalid
echo.
echo Opción inválida. Saliendo...
goto end

:end
echo.
echo ================================================================
echo PROCESO COMPLETADO
echo ================================================================
echo.

if exist "bin\*.apk" (
    echo ✅ ¡Compilación exitosa!
    echo.
    echo Archivos generados:
    dir bin\*.apk /b
    echo.
    echo El APK se encuentra en la carpeta 'bin\'
    echo.
    echo Para instalar en tu dispositivo Android:
    echo 1. Conecta tu dispositivo con USB debugging habilitado
    echo 2. Ejecutar: adb install bin\nombre_del_archivo.apk
    echo 3. O copia el APK a tu dispositivo e instálalo manualmente
    echo.
    echo ¿Quieres abrir la carpeta bin? (s/n)
    set /p abrir=
    if /i "%abrir%"=="s" (
        start bin
    )
) else (
    echo ❌ Error en la compilación.
    echo.
    echo Posibles soluciones:
    echo 1. Verificar que ANDROID_HOME esté configurado
    echo 2. Verificar que JAVA_HOME apunte a Java 8
    echo 3. Instalar dependencias: instalar_dependencias.bat
    echo 4. Limpiar y recompilar: buildozer android clean
    echo.
    echo Para más detalles, revisar los logs de error arriba.
)

echo.
echo Presiona cualquier tecla para cerrar...
pause >nul