@echo off
chcp 65001 >nul
title Instalar Java 8 para Android Development

echo.
echo ================================================================
echo    INSTALADOR DE JAVA 8 (OpenJDK) PARA ANDROID
echo ================================================================
echo.
echo Este script descargará e instalará Java 8 necesario para
echo compilar aplicaciones Android con Buildozer.
echo.
echo IMPORTANTE: Java 8 es requerido específicamente para Android.
echo ================================================================
echo.

pause

echo Descargando Java 8 (OpenJDK)...
echo.

:: Crear directorio temporal
if not exist "C:\temp" mkdir "C:\temp"

:: Descargar Java 8 OpenJDK
echo [1/3] Descargando OpenJDK 8...
powershell -Command "Invoke-WebRequest -Uri 'https://github.com/adoptium/temurin8-binaries/releases/download/jdk8u392-b08/OpenJDK8U-jdk_x64_windows_hotspot_8u392b08.msi' -OutFile 'C:\temp\java8_installer.msi'"

if %errorlevel% neq 0 (
    echo ERROR: No se pudo descargar Java 8
    pause
    exit /b 1
)

echo.
echo [2/3] Instalando Java 8...
echo.

:: Instalar Java 8
msiexec /i "C:\temp\java8_installer.msi" /quiet

if %errorlevel% neq 0 (
    echo ERROR: No se pudo instalar Java 8
    pause
    exit /b 1
)

echo.
echo [3/3] Configurando variables de entorno...
echo.

:: Configurar JAVA_HOME
for /f "tokens=2*" %%a in ('reg query "HKLM\SOFTWARE\JavaSoft\Java Development Kit\1.8" /v JavaHome 2^>nul') do set JAVA_HOME=%%b

if defined JAVA_HOME (
    echo Configurando JAVA_HOME: %JAVA_HOME%
    setx JAVA_HOME "%JAVA_HOME%" /M
    setx PATH "%PATH%;%JAVA_HOME%\bin" /M
) else (
    echo Configurando JAVA_HOME manualmente...
    setx JAVA_HOME "C:\Program Files\Eclipse Adoptium\jdk-8.0.392.8-hotspot" /M
    setx PATH "%PATH%;C:\Program Files\Eclipse Adoptium\jdk-8.0.392.8-hotspot\bin" /M
)

echo.
echo ================================================================
echo INSTALACIÓN COMPLETADA
echo ================================================================
echo.
echo Java 8 ha sido instalado correctamente.
echo.
echo Variables de entorno configuradas:
echo   JAVA_HOME = %JAVA_HOME%
echo   PATH actualizado con Java bin
echo.
echo IMPORTANTE: Reinicia la terminal o el sistema para que
echo las variables de entorno tomen efecto.
echo.
echo Próximos pasos:
echo 1. Reiniciar terminal
echo 2. Verificar: java -version
echo 3. Instalar Android Studio
echo 4. Compilar APK con buildozer
echo.
echo ================================================================
echo.

:: Limpiar archivos temporales
del "C:\temp\java8_installer.msi" 2>nul

echo ¿Quieres verificar la instalación ahora? (s/n)
set /p verificar=

if /i "%verificar%"=="s" (
    echo.
    echo Verificando instalación de Java...
    java -version
    echo.
    if %errorlevel% equ 0 (
        echo ✅ Java 8 instalado correctamente
    ) else (
        echo ❌ Problema con la instalación - reinicia la terminal
    )
)

echo.
echo Presiona cualquier tecla para cerrar...
pause >nul