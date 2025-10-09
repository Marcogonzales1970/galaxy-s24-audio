@echo off
chcp 65001 >nul
title Instalar Android Studio para Android Development

echo.
echo ================================================================
echo    INSTALADOR DE ANDROID STUDIO PARA ANDROID DEVELOPMENT
echo ================================================================
echo.
echo Este script descargará e instalará Android Studio con todos
echo los componentes necesarios para compilar apps Android.
echo.
echo Componentes a instalar:
echo   * Android Studio IDE
echo   * Android SDK Platform 31
echo   * Android SDK Build Tools 31.0.0
echo   * Android SDK Platform Tools
echo.
echo ================================================================
echo.

pause

echo Descargando Android Studio...
echo.

:: Crear directorio temporal
if not exist "C:\temp" mkdir "C:\temp"

:: Descargar Android Studio
echo [1/4] Descargando Android Studio (puede tardar varios minutos)...
powershell -Command "Invoke-WebRequest -Uri 'https://redirector.gvt1.com/edgedl/android/studio/install/2023.1.1.28/android-studio-2023.1.1.28-windows.exe' -OutFile 'C:\temp\android_studio_installer.exe'"

if %errorlevel% neq 0 (
    echo ERROR: No se pudo descargar Android Studio
    pause
    exit /b 1
)

echo.
echo [2/4] Instalando Android Studio...
echo.
echo IMPORTANTE: Durante la instalación:
echo 1. Acepta la configuración por defecto
echo 2. Instala Android SDK Platform 31
echo 3. Instala Build Tools 31.0.0
echo.

:: Instalar Android Studio
"C:\temp\android_studio_installer.exe"

echo.
echo [3/4] Esperando que completes la instalación...
echo.
echo Una vez que Android Studio esté instalado:
echo 1. Abre Android Studio
echo 2. Ve a Tools > SDK Manager
echo 3. Instala Android API 31 si no está instalado
echo 4. Instala Build Tools 31.0.0
echo 5. Acepta las licencias
echo.

pause

echo [4/4] Configurando variables de entorno...
echo.

:: Configurar ANDROID_HOME
set "ANDROID_HOME=%LOCALAPPDATA%\Android\Sdk"
echo Configurando ANDROID_HOME: %ANDROID_HOME%
setx ANDROID_HOME "%ANDROID_HOME%" /M

:: Actualizar PATH
setx PATH "%PATH%;%ANDROID_HOME%\platform-tools;%ANDROID_HOME%\tools;%ANDROID_HOME%\tools\bin" /M

echo.
echo ================================================================
echo INSTALACIÓN COMPLETADA
echo ================================================================
echo.
echo Android Studio ha sido instalado.
echo.
echo Variables de entorno configuradas:
echo   ANDROID_HOME = %ANDROID_HOME%
echo   PATH actualizado con Android tools
echo.
echo PASOS FINALES IMPORTANTES:
echo 1. Abrir Android Studio
echo 2. Ir a Tools > SDK Manager
echo 3. Instalar Android API 31
echo 4. Instalar Build Tools 31.0.0
echo 5. Aceptar todas las licencias
echo 6. Reiniciar terminal
echo.
echo Después ejecutar:
echo   adb version (para verificar)
echo   buildozer android debug (para compilar tu app)
echo.
echo ================================================================
echo.

:: Limpiar archivos temporales
del "C:\temp\android_studio_installer.exe" 2>nul

echo ¿Quieres abrir Android Studio para completar la configuración? (s/n)
set /p abrir=

if /i "%abrir%"=="s" (
    echo.
    echo Abriendo Android Studio...
    start "" "%LOCALAPPDATA%\Android\android-studio\bin\studio64.exe" 2>nul
    if %errorlevel% neq 0 (
        echo No se pudo abrir automáticamente. Búscalo en el menú de inicio.
    )
)

echo.
echo Presiona cualquier tecla para cerrar...
pause >nul