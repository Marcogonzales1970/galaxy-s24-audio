"""
ECOSISTEMA EDUCATIVO - SCRIPT DE INSTALACIÓN Y VERIFICACIÓN
==========================================================

Este script automatiza la instalación y configuración inicial del sistema.
Verifica dependencias, configura el entorno y prepara el sistema para uso inmediato.

Uso: python setup.py
"""

import os
import sys
import subprocess
import json
from datetime import datetime
import platform

class EcosistemaSetup:
    def __init__(self):
        self.system_info = {
            "os": platform.system(),
            "python_version": sys.version,
            "platform": platform.platform(),
            "architecture": platform.architecture()[0]
        }
        self.errors = []
        self.warnings = []
        self.success_count = 0

    def print_header(self):
        """Imprime header del sistema"""
        print("=" * 60)
        print("🚀 ECOSISTEMA EDUCATIVO - CONFIGURACIÓN INICIAL")
        print("=" * 60)
        print(f"Sistema: {self.system_info['os']}")
        print(f"Python: {sys.version.split()[0]}")
        print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        print()

    def check_python_version(self):
        """Verifica versión de Python"""
        print("🔍 Verificando versión de Python...")

        if sys.version_info < (3, 8):
            self.errors.append("Se requiere Python 3.8 o superior")
            print("❌ Python 3.8+ requerido")
            return False
        else:
            print(f"✅ Python {sys.version.split()[0]} - OK")
            self.success_count += 1
            return True

    def check_pip(self):
        """Verifica que pip esté disponible"""
        print("\n🔍 Verificando pip...")

        try:
            import pip
            result = subprocess.run([sys.executable, "-m", "pip", "--version"],
                                   capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ pip disponible - {result.stdout.strip()}")
                self.success_count += 1
                return True
            else:
                self.errors.append("pip no funciona correctamente")
                print("❌ Error con pip")
                return False
        except ImportError:
            self.errors.append("pip no está instalado")
            print("❌ pip no encontrado")
            return False

    def install_dependencies(self):
        """Instala dependencias desde requirements.txt"""
        print("\n📦 Instalando dependencias...")

        if not os.path.exists("requirements.txt"):
            self.errors.append("requirements.txt no encontrado")
            print("❌ requirements.txt no encontrado")
            return False

        try:
            print("Instalando paquetes (esto puede tomar varios minutos)...")
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
            ], capture_output=True, text=True)

            if result.returncode == 0:
                print("✅ Dependencias instaladas correctamente")
                self.success_count += 1
                return True
            else:
                self.errors.append(f"Error instalando dependencias: {result.stderr}")
                print(f"❌ Error: {result.stderr[:100]}...")
                return False

        except Exception as e:
            self.errors.append(f"Excepción instalando dependencias: {str(e)}")
            print(f"❌ Excepción: {str(e)}")
            return False

    def verify_critical_modules(self):
        """Verifica que módulos críticos se puedan importar"""
        print("\n🔍 Verificando módulos críticos...")

        critical_modules = [
            ("tkinter", "Interfaz gráfica"),
            ("pygame", "Reproducción de audio"),
            ("numpy", "Computación numérica"),
            ("matplotlib", "Gráficos"),
            ("sqlite3", "Base de datos"),
            ("threading", "Multihilo"),
            ("json", "Manejo de JSON")
        ]

        failed_modules = []

        for module_name, description in critical_modules:
            try:
                __import__(module_name)
                print(f"✅ {module_name:12} - {description}")
                self.success_count += 1
            except ImportError:
                print(f"❌ {module_name:12} - {description} (FALTANTE)")
                failed_modules.append(module_name)

        if failed_modules:
            self.errors.append(f"Módulos faltantes: {', '.join(failed_modules)}")
            return False

        return True

    def verify_optional_modules(self):
        """Verifica módulos opcionales para funcionalidad completa"""
        print("\n🔍 Verificando módulos opcionales...")

        optional_modules = [
            ("transformers", "Modelos de IA"),
            ("torch", "Deep Learning"),
            ("librosa", "Análisis de audio"),
            ("pydub", "Procesamiento de audio"),
            ("requests", "Peticiones HTTP"),
            ("googletrans", "Traducción"),
            ("openai", "OpenAI API"),
            ("spotipy", "Spotify API"),
            ("wikipedia", "Wikipedia API")
        ]

        missing_optional = []

        for module_name, description in optional_modules:
            try:
                __import__(module_name)
                print(f"✅ {module_name:15} - {description}")
                self.success_count += 1
            except ImportError:
                print(f"⚠️  {module_name:15} - {description} (opcional)")
                missing_optional.append(module_name)

        if missing_optional:
            self.warnings.append(f"Módulos opcionales faltantes: {', '.join(missing_optional)}")

        return True

    def create_initial_config(self):
        """Crea configuraciones iniciales"""
        print("\n⚙️ Creando configuraciones iniciales...")

        try:
            # Configuración del launcher
            launcher_config = {
                "version": "1.0.0",
                "first_run": True,
                "auto_start": False,
                "notifications": True,
                "auto_update": False,
                "theme": "dark",
                "language": "es",
                "setup_date": datetime.now().isoformat()
            }

            with open("launcher_config.json", "w", encoding="utf-8") as f:
                json.dump(launcher_config, f, indent=4, ensure_ascii=False)

            print("✅ launcher_config.json creado")
            self.success_count += 1

            # Crear directorio de datos si no existe
            data_dirs = ["data", "logs", "cache", "downloads", "exports"]
            for dir_name in data_dirs:
                if not os.path.exists(dir_name):
                    os.makedirs(dir_name)
                    print(f"✅ Directorio '{dir_name}' creado")

            return True

        except Exception as e:
            self.errors.append(f"Error creando configuración: {str(e)}")
            print(f"❌ Error: {str(e)}")
            return False

    def verify_file_structure(self):
        """Verifica que todos los archivos principales estén presentes"""
        print("\n📁 Verificando estructura de archivos...")

        required_files = [
            "MainLauncher.py",
            "ReproductorAudioAvanzado.py",
            "ReproductorEducativoGeneral.py",
            "AIContentAnalyzer.py",
            "AIRecommendationSystem.py",
            "SubtitleGenerator.py",
            "DownloadSystem.py",
            "EducationalAPIs.py",
            "CloudSync.py",
            "VoiceRecognition.py",
            "TranslationSystem.py",
            "AnkiExport.py",
            "ThemeSystem.py",
            "InteractiveDashboard.py",
            "requirements.txt",
            "README.md"
        ]

        missing_files = []

        for file_name in required_files:
            if os.path.exists(file_name):
                print(f"✅ {file_name}")
                self.success_count += 1
            else:
                print(f"❌ {file_name} (FALTANTE)")
                missing_files.append(file_name)

        if missing_files:
            self.errors.append(f"Archivos faltantes: {', '.join(missing_files)}")
            return False

        return True

    def test_basic_functionality(self):
        """Prueba funcionalidad básica"""
        print("\n🧪 Probando funcionalidad básica...")

        try:
            # Probar imports básicos
            import tkinter as tk
            print("✅ Tkinter importado correctamente")

            # Probar creación de ventana simple
            root = tk.Tk()
            root.withdraw()  # Ocultar ventana
            root.destroy()
            print("✅ Ventana Tkinter creada y destruida")

            # Probar JSON
            test_data = {"test": "data"}
            json_str = json.dumps(test_data)
            parsed = json.loads(json_str)
            print("✅ JSON funcionando")

            # Probar threading
            import threading
            test_thread = threading.Thread(target=lambda: None)
            print("✅ Threading disponible")

            self.success_count += 4
            return True

        except Exception as e:
            self.errors.append(f"Error en pruebas básicas: {str(e)}")
            print(f"❌ Error: {str(e)}")
            return False

    def create_desktop_shortcut(self):
        """Crea acceso directo en el escritorio (Windows)"""
        print("\n🔗 Creando acceso directo...")

        if self.system_info["os"] != "Windows":
            print("ℹ️  Acceso directo solo disponible en Windows")
            return True

        try:
            import winshell
            from win32com.client import Dispatch

            desktop = winshell.desktop()
            path = os.path.join(desktop, "Ecosistema Educativo.lnk")
            target = os.path.join(os.getcwd(), "MainLauncher.py")
            wDir = os.getcwd()
            icon = target

            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(path)
            shortcut.Targetpath = sys.executable
            shortcut.Arguments = f'"{target}"'
            shortcut.WorkingDirectory = wDir
            shortcut.IconLocation = icon
            shortcut.save()

            print("✅ Acceso directo creado en el escritorio")
            self.success_count += 1
            return True

        except ImportError:
            self.warnings.append("pywin32 no disponible para crear acceso directo")
            print("⚠️  pywin32 no disponible para acceso directo")
            return True
        except Exception as e:
            self.warnings.append(f"No se pudo crear acceso directo: {str(e)}")
            print(f"⚠️  No se pudo crear acceso directo: {str(e)}")
            return True

    def generate_setup_report(self):
        """Genera reporte final de la instalación"""
        print("\n" + "=" * 60)
        print("📊 REPORTE DE INSTALACIÓN")
        print("=" * 60)

        print(f"✅ Verificaciones exitosas: {self.success_count}")
        print(f"❌ Errores encontrados: {len(self.errors)}")
        print(f"⚠️  Advertencias: {len(self.warnings)}")

        if self.errors:
            print("\n❌ ERRORES:")
            for i, error in enumerate(self.errors, 1):
                print(f"   {i}. {error}")

        if self.warnings:
            print("\n⚠️  ADVERTENCIAS:")
            for i, warning in enumerate(self.warnings, 1):
                print(f"   {i}. {warning}")

        # Determinar estado general
        if not self.errors:
            print("\n🎉 ¡INSTALACIÓN COMPLETADA EXITOSAMENTE!")
            print("\nPróximo paso:")
            print("   python MainLauncher.py")
            return True
        else:
            print("\n❌ INSTALACIÓN INCOMPLETA")
            print("\nSoluciona los errores antes de continuar.")
            return False

    def run_setup(self):
        """Ejecuta todo el proceso de setup"""
        self.print_header()

        # Verificaciones básicas
        if not self.check_python_version():
            return False

        if not self.check_pip():
            return False

        # Verificar estructura
        self.verify_file_structure()

        # Instalar dependencias
        self.install_dependencies()

        # Verificaciones post-instalación
        self.verify_critical_modules()
        self.verify_optional_modules()

        # Configuración inicial
        self.create_initial_config()

        # Pruebas básicas
        self.test_basic_functionality()

        # Extras
        self.create_desktop_shortcut()

        # Reporte final
        return self.generate_setup_report()

def main():
    """Función principal"""
    try:
        setup = EcosistemaSetup()
        success = setup.run_setup()

        if success:
            print("\n🚀 ¡El Ecosistema Educativo está listo para usar!")

            # Preguntar si quiere iniciar ahora
            try:
                response = input("\n¿Deseas iniciar el sistema ahora? (s/n): ").lower().strip()
                if response in ['s', 'si', 'sí', 'y', 'yes']:
                    print("\n🚀 Iniciando Ecosistema Educativo...")
                    subprocess.run([sys.executable, "MainLauncher.py"])
            except KeyboardInterrupt:
                print("\n\n👋 ¡Hasta pronto!")
        else:
            print("\n❌ Instalación fallida. Revisa los errores arriba.")

    except KeyboardInterrupt:
        print("\n\n⏹️  Instalación cancelada por el usuario.")
    except Exception as e:
        print(f"\n❌ Error inesperado: {str(e)}")

if __name__ == "__main__":
    main()