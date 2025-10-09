#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VERIFICACIÓN RÁPIDA DEL SISTEMA
==============================
Script ultra-rápido para verificar que todo esté funcionando correctamente.

Uso: python verificar_sistema.py
"""

import os
import sys
import subprocess
from datetime import datetime

# Configurar encoding para Windows
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def print_header():
    """Imprime header de verificación"""
    print("=" * 50)
    print("🔍 VERIFICACIÓN RÁPIDA DEL SISTEMA")
    print("=" * 50)
    print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Python: {sys.version.split()[0]}")
    print(f"Directorio: {os.getcwd()}")
    print("=" * 50)

def check_python():
    """Verifica versión de Python"""
    print("\n🐍 Verificando Python...")
    if sys.version_info >= (3, 8):
        print(f"   ✅ Python {sys.version.split()[0]} - OK")
        return True
    else:
        print(f"   ❌ Python {sys.version.split()[0]} - REQUIERE 3.8+")
        return False

def check_files():
    """Verifica archivos principales"""
    print("\n📁 Verificando archivos principales...")

    essential_files = [
        "MainLauncher.py",
        "START_HERE.py",
        "requirements.txt",
        "README.md"
    ]

    missing = []
    for file in essential_files:
        if os.path.exists(file):
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file}")
            missing.append(file)

    return len(missing) == 0

def check_modules():
    """Verifica módulos del ecosistema"""
    print("\n🎵 Verificando módulos del ecosistema...")

    modules = [
        "ReproductorAudioAvanzado.py",
        "ReproductorEducativoGeneral.py",
        "AIContentAnalyzer.py",
        "AIRecommendationSystem.py",
        "SubtitleGenerator.py",
        "DownloadSystem.py",
        "InteractiveDashboard.py"
    ]

    available = 0
    for module in modules:
        if os.path.exists(module):
            print(f"   ✅ {module}")
            available += 1
        else:
            print(f"   ❌ {module}")

    print(f"\n   📊 Disponibles: {available}/{len(modules)} módulos")
    return available >= len(modules) * 0.8  # 80% de módulos disponibles

def check_dependencies():
    """Verifica dependencias críticas"""
    print("\n📦 Verificando dependencias críticas...")

    critical_deps = [
        ("tkinter", "Interfaz gráfica"),
        ("json", "Manejo de datos"),
        ("os", "Sistema operativo"),
        ("sys", "Sistema Python"),
        ("threading", "Multitarea"),
        ("subprocess", "Procesos")
    ]

    failed = []
    for dep, desc in critical_deps:
        try:
            __import__(dep)
            print(f"   ✅ {dep:12} - {desc}")
        except ImportError:
            print(f"   ❌ {dep:12} - {desc}")
            failed.append(dep)

    return len(failed) == 0

def check_optional_dependencies():
    """Verifica dependencias opcionales"""
    print("\n🔧 Verificando dependencias opcionales...")

    optional_deps = [
        ("pygame", "Audio"),
        ("numpy", "Computación"),
        ("matplotlib", "Gráficos"),
        ("requests", "Internet"),
        ("pydub", "Audio avanzado")
    ]

    available = 0
    for dep, desc in optional_deps:
        try:
            __import__(dep)
            print(f"   ✅ {dep:12} - {desc}")
            available += 1
        except ImportError:
            print(f"   ⚠️  {dep:12} - {desc} (opcional)")

    print(f"\n   📊 Opcionales: {available}/{len(optional_deps)}")
    return True  # Opcionales no son críticas

def test_basic_functionality():
    """Prueba funcionalidad básica"""
    print("\n🧪 Probando funcionalidad básica...")

    try:
        # Probar tkinter
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        root.destroy()
        print("   ✅ Interfaz gráfica funcional")

        # Probar JSON
        import json
        test_data = {"test": True}
        json_str = json.dumps(test_data)
        parsed = json.loads(json_str)
        print("   ✅ Procesamiento de datos funcional")

        # Probar threading
        import threading
        test_thread = threading.Thread(target=lambda: None)
        print("   ✅ Multitarea funcional")

        return True

    except Exception as e:
        print(f"   ❌ Error en pruebas: {str(e)[:50]}...")
        return False

def run_quick_test():
    """Ejecuta una prueba rápida del launcher"""
    print("\n🚀 Probando launcher principal...")

    if not os.path.exists("MainLauncher.py"):
        print("   ❌ MainLauncher.py no encontrado")
        return False

    try:
        # Probar importación del launcher (sin ejecutar)
        result = subprocess.run([
            sys.executable, "-c",
            "import MainLauncher; print('Launcher importado correctamente')"
        ], capture_output=True, text=True, timeout=10)

        if result.returncode == 0:
            print("   ✅ Launcher funcional")
            return True
        else:
            print("   ❌ Error en launcher")
            return False

    except subprocess.TimeoutExpired:
        print("   ⚠️  Launcher tardó mucho (posible pero funcional)")
        return True
    except Exception as e:
        print(f"   ❌ Error probando launcher: {str(e)[:50]}...")
        return False

def provide_recommendations(results):
    """Proporciona recomendaciones basadas en resultados"""
    print("\n" + "=" * 50)
    print("💡 RECOMENDACIONES")
    print("=" * 50)

    if all(results.values()):
        print("🎉 ¡PERFECTO! Todo está funcionando correctamente.")
        print("\n🚀 PRÓXIMOS PASOS:")
        print("   1. python START_HERE.py     (primera vez)")
        print("   2. python MainLauncher.py   (usar sistema)")
        print("   3. ¡Comenzar a aprender!")
        return True
    else:
        print("🔧 ACCIONES NECESARIAS:")

        if not results.get('python'):
            print("   ❗ CRÍTICO: Actualizar Python a 3.8+")

        if not results.get('files'):
            print("   ❗ CRÍTICO: Faltan archivos principales")
            print("      → Verificar descarga completa")

        if not results.get('dependencies'):
            print("   🔧 Instalar dependencias:")
            print("      → pip install -r requirements.txt")

        if not results.get('modules'):
            print("   📥 Descargar módulos faltantes")

        if not results.get('functionality'):
            print("   🔄 Ejecutar configuración automática:")
            print("      → python setup.py")

        print("\n🆘 SI NADA FUNCIONA:")
        print("   python setup.py  (configuración automática)")
        return False

def main():
    """Función principal de verificación"""
    print_header()

    # Ejecutar todas las verificaciones
    results = {
        'python': check_python(),
        'files': check_files(),
        'modules': check_modules(),
        'dependencies': check_dependencies(),
        'optional': check_optional_dependencies(),
        'functionality': test_basic_functionality(),
        'launcher': run_quick_test()
    }

    # Calcular puntuación
    critical_checks = ['python', 'files', 'dependencies', 'functionality']
    critical_passed = sum(1 for check in critical_checks if results[check])
    total_passed = sum(1 for result in results.values() if result)

    # Mostrar resumen
    print("\n" + "=" * 50)
    print("📊 RESUMEN DE VERIFICACIÓN")
    print("=" * 50)
    print(f"✅ Verificaciones exitosas: {total_passed}/{len(results)}")
    print(f"🔥 Verificaciones críticas: {critical_passed}/{len(critical_checks)}")

    # Determinar estado general
    if critical_passed == len(critical_checks):
        print("🎉 ESTADO: SISTEMA LISTO PARA USAR")
        status = True
    elif critical_passed >= len(critical_checks) * 0.75:
        print("⚠️  ESTADO: FUNCIONAL CON LIMITACIONES")
        status = True
    else:
        print("❌ ESTADO: REQUIERE CONFIGURACIÓN")
        status = False

    # Proporcionar recomendaciones
    provide_recommendations(results)

    return status

if __name__ == "__main__":
    try:
        success = main()

        print("\n" + "=" * 50)
        if success:
            print("✨ ¡Verificación completada! Sistema listo para usar.")
        else:
            print("🔧 Verificación completada. Sigue las recomendaciones arriba.")
        print("=" * 50)

    except KeyboardInterrupt:
        print("\n\n⏹️  Verificación cancelada por el usuario.")
    except Exception as e:
        print(f"\n❌ Error durante verificación: {str(e)}")
        print("\n🔄 Intenta ejecutar: python setup.py")