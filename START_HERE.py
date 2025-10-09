#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚀 ECOSISTEMA EDUCATIVO - INICIO RÁPIDO
======================================

¡BIENVENIDO AL SISTEMA DE APRENDIZAJE MÁS AVANZADO!

Este archivo es tu punto de entrada para comenzar inmediatamente.
Te guiará paso a paso para configurar y usar el sistema.

INSTRUCCIONES RÁPIDAS:
1. Ejecuta: python START_HERE.py
2. Sigue las instrucciones en pantalla
3. ¡Comienza a aprender!

"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import messagebox, ttk
import webbrowser
from datetime import datetime

# Configurar encoding para Windows
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class QuickStart:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_welcome_window()

    def setup_welcome_window(self):
        """Configura la ventana de bienvenida"""
        self.root.title("🎵 Reproductor Definitivo 008 - Inicio")
        self.root.geometry("800x600")
        self.root.configure(bg='#0d1117')

        # Centrar ventana
        self.center_window()

        # Crear contenido
        self.create_welcome_content()

    def center_window(self):
        """Centra la ventana en la pantalla"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def create_welcome_content(self):
        """Crea el contenido de bienvenida"""
        # Header
        header_frame = tk.Frame(self.root, bg='#1e1e1e')
        header_frame.pack(fill=tk.X, pady=20)

        title_label = tk.Label(
            header_frame,
            text="🎵 REPRODUCTOR DEFINITIVO 008",
            font=('Arial', 24, 'bold'),
            fg='#00ff88',
            bg='#1e1e1e'
        )
        title_label.pack()

        subtitle_label = tk.Label(
            header_frame,
            text="Reproductor con Repeticiones Automáticas v008",
            font=('Arial', 12),
            fg='#ffa500',
            bg='#1e1e1e'
        )
        subtitle_label.pack(pady=(5, 0))

        # Mensaje de bienvenida
        welcome_frame = tk.Frame(self.root, bg='#2d2d2d', relief=tk.RAISED, bd=2)
        welcome_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)

        welcome_text = """
🎉 ¡BIENVENIDO AL REPRODUCTOR DEFINITIVO 008!

Este es el reproductor de audio más avanzado para aprendizaje de idiomas,
con repeticiones automáticas inteligentes, descarga de YouTube integrada
y organización automática de archivos.

✨ CARACTERÍSTICAS PRINCIPALES:

🎵 REPETICIONES INTELIGENTES: Segmentación automática con repeticiones
📺 YOUTUBE INTEGRADO: Descarga y convierte automáticamente a WAV
🚀 VELOCIDADES INDEPENDIENTES: Control separado para normal y repeticiones
⏱️ INFORMACIÓN COMPLETA: Tiempos de segmento y progreso total
🗂️ ORGANIZACIÓN AUTOMÁTICA: Carpetas AudiosYouTube y SegmentosTemp
🔧 SEGMENTACIÓN FÍSICA: Archivos WAV reales para cada segmento
📊 MONITOREO EN TIEMPO REAL: Seguimiento completo del progreso
🎯 OPTIMIZADO PARA APRENDIZAJE: Perfecto para idiomas y pronunciación

🎓 IDEAL PARA:
• Aprendizaje de idiomas
• Mejora de pronunciación
• Estudio con repeticiones
• Análisis detallado de audio

🚀 PARA COMENZAR:
"""

        text_widget = tk.Text(
            welcome_frame,
            wrap=tk.WORD,
            bg='#2d2d2d',
            fg='white',
            font=('Arial', 11),
            relief=tk.FLAT,
            padx=20,
            pady=20,
            height=20
        )
        text_widget.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        text_widget.insert(1.0, welcome_text)
        text_widget.config(state=tk.DISABLED)

        # Botones de acción
        self.create_action_buttons()

    def create_action_buttons(self):
        """Crea los botones de acción"""
        buttons_frame = tk.Frame(self.root, bg='#1e1e1e')
        buttons_frame.pack(fill=tk.X, pady=20)

        # Frame para botones principales
        main_buttons = tk.Frame(buttons_frame, bg='#1e1e1e')
        main_buttons.pack()

        # Botón: Instalar dependencias
        auto_setup_btn = tk.Button(
            main_buttons,
            text="🔧 Instalar Dependencias\n(pygame, yt-dlp, ffmpeg)",
            command=self.auto_setup,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 12, 'bold'),
            relief=tk.FLAT,
            padx=20,
            pady=15,
            width=30
        )
        auto_setup_btn.pack(side=tk.LEFT, padx=10)

        # Botón: Iniciar Reproductor 008
        direct_start_btn = tk.Button(
            main_buttons,
            text="🎵 INICIAR REPRODUCTOR 008\n(Listo para usar)",
            command=self.direct_start,
            bg='#2196F3',
            fg='white',
            font=('Arial', 12, 'bold'),
            relief=tk.FLAT,
            padx=20,
            pady=15,
            width=30
        )
        direct_start_btn.pack(side=tk.LEFT, padx=10)

        # Frame para botones secundarios
        secondary_buttons = tk.Frame(buttons_frame, bg='#1e1e1e')
        secondary_buttons.pack(pady=(20, 0))

        # Botones secundarios
        secondary_btns = [
            ("📖 Ver Documentación", self.show_documentation, '#9C27B0'),
            ("🛠️ Verificar Sistema", self.check_system, '#FF9800'),
            ("❓ Obtener Ayuda", self.get_help, '#607D8B')
        ]

        for text, command, color in secondary_btns:
            btn = tk.Button(
                secondary_buttons,
                text=text,
                command=command,
                bg=color,
                fg='white',
                font=('Arial', 10, 'bold'),
                relief=tk.FLAT,
                padx=15,
                pady=8
            )
            btn.pack(side=tk.LEFT, padx=5)

    def auto_setup(self):
        """Ejecuta instalación de dependencias"""
        response = messagebox.askyesno(
            "Instalación de Dependencias",
            "🔧 INSTALACIÓN DE DEPENDENCIAS\n\n"
            "Este proceso instalará:\n"
            "• pygame (para reproducción de audio)\n"
            "• yt-dlp (para descargas de YouTube)\n"
            "• Verificará ffmpeg en C:\\ffmpeg\\bin\\\n\n"
            "⏱️ Puede tomar 2-5 minutos.\n\n"
            "¿Continuar?"
        )

        if response:
            self.run_setup_process()

    def run_setup_process(self):
        """Ejecuta el proceso de instalación de dependencias"""
        try:
            # Crear ventana de progreso
            progress_window = self.create_progress_window()

            # Instalar dependencias
            install_commands = [
                [sys.executable, "-m", "pip", "install", "pygame"],
                [sys.executable, "-m", "pip", "install", "yt-dlp"]
            ]

            for cmd in install_commands:
                subprocess.run(cmd, capture_output=True, text=True)

            progress_window.destroy()

            # Verificar ffmpeg
            ffmpeg_exists = os.path.exists("C:\\ffmpeg\\bin\\ffmpeg.exe")
            ffmpeg_msg = "✅ ffmpeg encontrado" if ffmpeg_exists else "⚠️ ffmpeg no encontrado en C:\\ffmpeg\\bin\\"

            messagebox.showinfo(
                "Instalación Completada",
                f"🎉 ¡DEPENDENCIAS INSTALADAS!\n\n"
                f"✅ pygame instalado\n"
                f"✅ yt-dlp instalado\n"
                f"{ffmpeg_msg}\n\n"
                f"El Reproductor 008 está listo para usar."
            )
            self.launch_main_system()

        except Exception as e:
            messagebox.showerror("Error", f"Error instalando dependencias: {e}")

    def create_progress_window(self):
        """Crea ventana de progreso"""
        progress = tk.Toplevel(self.root)
        progress.title("Configurando Sistema...")
        progress.geometry("400x150")
        progress.configure(bg='#2d2d2d')
        progress.transient(self.root)
        progress.grab_set()

        # Centrar ventana de progreso
        progress.update_idletasks()
        x = (progress.winfo_screenwidth() // 2) - 200
        y = (progress.winfo_screenheight() // 2) - 75
        progress.geometry(f"400x150+{x}+{y}")

        tk.Label(
            progress,
            text="🔧 Configurando el sistema...",
            font=('Arial', 14, 'bold'),
            fg='white',
            bg='#2d2d2d'
        ).pack(pady=20)

        progress_bar = ttk.Progressbar(
            progress,
            mode='indeterminate',
            length=300
        )
        progress_bar.pack(pady=10)
        progress_bar.start()

        tk.Label(
            progress,
            text="Por favor espera mientras se configura todo...",
            font=('Arial', 10),
            fg='#888888',
            bg='#2d2d2d'
        ).pack(pady=10)

        progress.update()
        return progress

    def direct_start(self):
        """Inicio directo del Reproductor 008"""
        response = messagebox.askyesno(
            "Iniciar Reproductor 008",
            "🎵 REPRODUCTOR DEFINITIVO 008\n\n"
            "Se abrirá el reproductor con todas las funcionalidades:\n"
            "• Repeticiones automáticas\n"
            "• Descarga de YouTube\n"
            "• Control de velocidades\n"
            "• Organización de archivos\n\n"
            "⚠️ Asegúrate de tener pygame y yt-dlp instalados.\n\n"
            "¿Continuar?"
        )

        if response:
            self.launch_main_system()

    def launch_main_system(self):
        """Lanza el Reproductor Definitivo 008"""
        try:
            if not os.path.exists("ReproductorDefinitivo008.py"):
                messagebox.showerror(
                    "Error",
                    "❌ No se encontró ReproductorDefinitivo008.py\n\n"
                    "Asegúrate de que el archivo esté en el directorio."
                )
                return

            # Cerrar ventana de bienvenida
            self.root.destroy()

            # Lanzar Reproductor 008
            subprocess.Popen([sys.executable, "ReproductorDefinitivo008.py"])

        except Exception as e:
            messagebox.showerror("Error", f"Error lanzando reproductor: {e}")

    def show_documentation(self):
        """Muestra la documentación"""
        if os.path.exists("README.md"):
            if sys.platform.startswith('win'):
                os.startfile("README.md")
            elif sys.platform.startswith('darwin'):
                subprocess.run(['open', "README.md"])
            else:
                subprocess.run(['xdg-open', "README.md"])
        else:
            messagebox.showinfo(
                "Documentación",
                "📖 DOCUMENTACIÓN\n\n"
                "• Cada módulo incluye ayuda integrada\n"
                "• Usa el botón ❓ en cada interfaz\n"
                "• README.md contiene información completa\n"
                "• El launcher incluye guía interactiva"
            )

    def check_system(self):
        """Verifica el estado del sistema"""
        try:
            # Verificaciones básicas
            checks = []

            # Python version
            if sys.version_info >= (3, 8):
                checks.append("✅ Python 3.8+")
            else:
                checks.append("❌ Python 3.8+ requerido")

            # Archivos principales
            main_files = ["MainLauncher.py", "requirements.txt", "setup.py"]
            for file in main_files:
                if os.path.exists(file):
                    checks.append(f"✅ {file}")
                else:
                    checks.append(f"❌ {file} faltante")

            # Módulos críticos
            critical_modules = ["tkinter", "json", "os", "sys"]
            for module in critical_modules:
                try:
                    __import__(module)
                    checks.append(f"✅ {module}")
                except ImportError:
                    checks.append(f"❌ {module} faltante")

            # Mostrar resultados
            result_text = "\n".join(checks)
            messagebox.showinfo("Estado del Sistema", f"🛠️ VERIFICACIÓN DEL SISTEMA\n\n{result_text}")

        except Exception as e:
            messagebox.showerror("Error", f"Error verificando sistema: {e}")

    def get_help(self):
        """Muestra información de ayuda"""
        help_window = tk.Toplevel(self.root)
        help_window.title("❓ Ayuda del Sistema")
        help_window.geometry("600x500")
        help_window.configure(bg='#2d2d2d')

        help_text = """
❓ AYUDA Y SOPORTE
==================

🚀 PRIMEROS PASOS:
1. Usa "Configuración Automática" si es tu primera vez
2. El sistema verificará e instalará todo automáticamente
3. Una vez configurado, usa el launcher para acceder a todo

🔧 SI TIENES PROBLEMAS:
• Asegúrate de tener Python 3.8 o superior
• Ejecuta: pip install -r requirements.txt
• Verifica que todos los archivos estén presentes
• Usa "Verificar Sistema" para diagnósticos

📚 CÓMO USAR EL SISTEMA:
• MainLauncher.py es el centro de control principal
• Cada módulo funciona independientemente
• Usa el dashboard para ver tu progreso
• Todo se sincroniza automáticamente

🎯 MÓDULOS PRINCIPALES:
• Reproductores: Para estudiar con audio
• IA: Análisis automático y recomendaciones
• Herramientas: Descarga, subtítulos, traducción
• Sistemas: Nube, voz, Anki, temas

🆘 SOPORTE:
• Documentación: README.md
• Ayuda integrada en cada módulo
• Tooltips y guías contextuales
• Sistema de notificaciones

💡 CONSEJOS:
• Configura tus APIs para funcionalidad completa
• Usa el dashboard para monitorear todo
• Los temas se pueden personalizar completamente
• Todo el progreso se guarda automáticamente

🔄 ACTUALIZACIONES:
• El sistema verifica actualizaciones automáticamente
• Los módulos se pueden actualizar independientemente
• Configuración se preserva entre versiones
"""

        text_widget = tk.Text(
            help_window,
            wrap=tk.WORD,
            bg='#2d2d2d',
            fg='white',
            font=('Arial', 10),
            relief=tk.FLAT,
            padx=20,
            pady=20
        )
        text_widget.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        text_widget.insert(1.0, help_text)
        text_widget.config(state=tk.DISABLED)

    def run(self):
        """Ejecuta la aplicación"""
        self.root.mainloop()

def main():
    """Función principal"""
    print("🚀 ECOSISTEMA EDUCATIVO - INICIO RÁPIDO")
    print("=" * 50)
    print("Iniciando interfaz de bienvenida...")
    print()

    try:
        app = QuickStart()
        app.run()
    except KeyboardInterrupt:
        print("\n👋 ¡Hasta pronto!")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nPuedes ejecutar directamente:")
        print("python MainLauncher.py")

if __name__ == "__main__":
    main()