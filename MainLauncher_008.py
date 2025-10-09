#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LAUNCHER PRINCIPAL - REPRODUCTOR DEFINITIVO 008
===============================================
Centro de Control para el Reproductor de Audio con Repeticiones Automáticas

Versión: 008
Optimizado para: Aprendizaje de idiomas con repeticiones inteligentes
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import threading
import webbrowser

# Configurar encoding para Windows
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class MainLauncher008:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_main_window()
        self.create_interface()

    def setup_main_window(self):
        """Configuración de la ventana principal"""
        self.root.title("🎵 Centro de Control - Reproductor 008")
        self.root.geometry("700x800")
        self.root.configure(bg='#0d1117')

        # Centrar ventana
        self.center_window()

    def center_window(self):
        """Centra la ventana en la pantalla"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def create_interface(self):
        """Crea la interfaz principal"""
        # Frame principal con scroll
        main_frame = tk.Frame(self.root, bg='#0d1117')
        main_frame.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(main_frame, bg='#0d1117')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#0d1117')

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Contenido principal
        content = tk.Frame(scrollable_frame, bg='#0d1117')
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        self.create_header(content)
        self.create_main_section(content)
        self.create_utilities_section(content)
        self.create_system_section(content)

        # Configurar scroll
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

    def create_header(self, parent):
        """Crear encabezado principal"""
        header_frame = tk.Frame(parent, bg='#0d1117')
        header_frame.pack(fill=tk.X, pady=(0, 20))

        # Título principal
        title_label = tk.Label(
            header_frame,
            text="🎵 REPRODUCTOR DEFINITIVO 008",
            font=('Arial', 24, 'bold'),
            fg='#00ff88',
            bg='#0d1117'
        )
        title_label.pack()

        # Subtítulo
        subtitle_label = tk.Label(
            header_frame,
            text="Centro de Control | Aprendizaje con Repeticiones Automáticas",
            font=('Arial', 12),
            fg='#ffa500',
            bg='#0d1117'
        )
        subtitle_label.pack(pady=(5, 0))

        # Información del sistema
        info_frame = tk.Frame(header_frame, bg='#1a1a1a', relief=tk.RAISED, bd=1)
        info_frame.pack(fill=tk.X, pady=(10, 0))

        info_text = f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M')} | 🖥️ Sistema listo | 🎯 Versión 008"
        info_label = tk.Label(
            info_frame,
            text=info_text,
            font=('Arial', 9),
            fg='#ffffff',
            bg='#1a1a1a'
        )
        info_label.pack(pady=8)

    def create_main_section(self, parent):
        """Crear sección principal del reproductor"""
        main_section = tk.LabelFrame(
            parent,
            text="🎵 REPRODUCTOR PRINCIPAL",
            fg='#00ff88',
            bg='#0d1117',
            font=('Arial', 14, 'bold')
        )
        main_section.pack(fill=tk.X, pady=(0, 15))

        # Descripción
        desc_label = tk.Label(
            main_section,
            text="El reproductor de audio más avanzado para aprendizaje de idiomas",
            font=('Arial', 10),
            fg='#ffffff',
            bg='#0d1117'
        )
        desc_label.pack(pady=(10, 15))

        # Características principales
        features_frame = tk.Frame(main_section, bg='#0d1117')
        features_frame.pack(fill=tk.X, padx=20, pady=(0, 15))

        features = [
            "✅ Repeticiones automáticas inteligentes",
            "✅ Descarga e integración de YouTube",
            "✅ Control independiente de velocidades",
            "✅ Organización automática de archivos",
            "✅ Segmentación física real del audio",
            "✅ Información completa de tiempo y progreso"
        ]

        for feature in features:
            feature_label = tk.Label(
                features_frame,
                text=feature,
                font=('Arial', 9),
                fg='#ffffff',
                bg='#0d1117',
                anchor='w'
            )
            feature_label.pack(fill=tk.X, pady=2)

        # Botones principales
        buttons_frame = tk.Frame(main_section, bg='#0d1117')
        buttons_frame.pack(pady=(10, 15))

        # Botón principal del reproductor
        main_btn = tk.Button(
            buttons_frame,
            text="🎵 INICIAR REPRODUCTOR 008",
            command=self.launch_reproductor_008,
            bg='#00ff88',
            fg='#000000',
            font=('Arial', 14, 'bold'),
            relief=tk.FLAT,
            padx=30,
            pady=15
        )
        main_btn.pack(pady=5)

        # Botón de documentación
        doc_btn = tk.Button(
            buttons_frame,
            text="📖 VER DOCUMENTACIÓN",
            command=self.show_documentation,
            bg='#2196F3',
            fg='white',
            font=('Arial', 10, 'bold'),
            relief=tk.FLAT,
            padx=20,
            pady=8
        )
        doc_btn.pack(pady=5)

    def create_utilities_section(self, parent):
        """Crear sección de utilidades"""
        utils_section = tk.LabelFrame(
            parent,
            text="🛠️ UTILIDADES COMPLEMENTARIAS",
            fg='#ffa500',
            bg='#0d1117',
            font=('Arial', 12, 'bold')
        )
        utils_section.pack(fill=tk.X, pady=(0, 15))

        # Grid de utilidades
        utils_grid = tk.Frame(utils_section, bg='#0d1117')
        utils_grid.pack(fill=tk.X, padx=20, pady=15)

        utilities = [
            ("🔄 Convertir MP4 a WAV", self.launch_converter, "#FF9800", 0, 0),
            ("🎧 Prueba de Carga WAV", self.launch_wav_test, "#9C27B0", 0, 1),
            ("🔊 Audio de Confirmación", self.launch_audio_confirm, "#4CAF50", 1, 0),
            ("🧹 Limpiar Temporales", self.clean_temp_files, "#F44336", 1, 1)
        ]

        for text, command, color, row, col in utilities:
            btn = tk.Button(
                utils_grid,
                text=text,
                command=command,
                bg=color,
                fg='white',
                font=('Arial', 9, 'bold'),
                relief=tk.FLAT,
                padx=15,
                pady=10,
                width=25
            )
            btn.grid(row=row, column=col, padx=5, pady=5, sticky='ew')

        # Configurar peso de columnas
        utils_grid.columnconfigure(0, weight=1)
        utils_grid.columnconfigure(1, weight=1)

    def create_system_section(self, parent):
        """Crear sección del sistema"""
        system_section = tk.LabelFrame(
            parent,
            text="⚙️ SISTEMA Y CONFIGURACIÓN",
            fg='#ff6600',
            bg='#0d1117',
            font=('Arial', 12, 'bold')
        )
        system_section.pack(fill=tk.X, pady=(0, 15))

        # Información del sistema
        info_frame = tk.Frame(system_section, bg='#0d1117')
        info_frame.pack(fill=tk.X, padx=20, pady=15)

        # Estado de dependencias
        self.create_dependencies_status(info_frame)

        # Botones del sistema
        system_buttons = tk.Frame(system_section, bg='#0d1117')
        system_buttons.pack(pady=(0, 15))

        sys_btns = [
            ("🔧 Instalar Dependencias", self.install_dependencies, "#4CAF50"),
            ("🔍 Verificar Sistema", self.verify_system, "#2196F3"),
            ("📂 Abrir Carpeta YouTube", self.open_youtube_folder, "#FF5722"),
            ("❓ Ayuda y Soporte", self.show_help, "#607D8B")
        ]

        for text, command, color in sys_btns:
            btn = tk.Button(
                system_buttons,
                text=text,
                command=command,
                bg=color,
                fg='white',
                font=('Arial', 9, 'bold'),
                relief=tk.FLAT,
                padx=15,
                pady=8
            )
            btn.pack(side=tk.LEFT, padx=5)

    def create_dependencies_status(self, parent):
        """Crear indicadores de estado de dependencias"""
        status_frame = tk.LabelFrame(
            parent,
            text="📊 Estado de Dependencias",
            fg='#ffffff',
            bg='#1a1a1a',
            font=('Arial', 10, 'bold')
        )
        status_frame.pack(fill=tk.X, pady=(0, 10))

        # Verificar dependencias
        deps_status = self.check_dependencies_status()

        for dep, status in deps_status.items():
            dep_frame = tk.Frame(status_frame, bg='#1a1a1a')
            dep_frame.pack(fill=tk.X, padx=10, pady=2)

            icon = "✅" if status else "❌"
            color = "#00ff88" if status else "#ff4444"

            tk.Label(
                dep_frame,
                text=f"{icon} {dep}",
                font=('Arial', 9),
                fg=color,
                bg='#1a1a1a',
                anchor='w'
            ).pack(side=tk.LEFT)

    def check_dependencies_status(self):
        """Verificar estado de todas las dependencias"""
        status = {}

        # Python
        status["Python 3.8+"] = sys.version_info >= (3, 8)

        # pygame
        try:
            import pygame
            status["pygame"] = True
        except ImportError:
            status["pygame"] = False

        # yt-dlp
        try:
            result = subprocess.run(["yt-dlp", "--version"],
                                  capture_output=True, text=True)
            status["yt-dlp"] = result.returncode == 0
        except:
            status["yt-dlp"] = False

        # ffmpeg
        status["ffmpeg"] = os.path.exists("C:\\ffmpeg\\bin\\ffmpeg.exe")

        # Archivo principal
        status["ReproductorDefinitivo008.py"] = os.path.exists("ReproductorDefinitivo008.py")

        return status

    # Métodos de comando
    def launch_reproductor_008(self):
        """Lanzar el Reproductor Definitivo 008"""
        try:
            if not os.path.exists("ReproductorDefinitivo008.py"):
                messagebox.showerror(
                    "Error",
                    "❌ No se encontró ReproductorDefinitivo008.py\n\n"
                    "Verifica que el archivo esté en el directorio actual."
                )
                return

            subprocess.Popen([sys.executable, "ReproductorDefinitivo008.py"])
            messagebox.showinfo(
                "Reproductor Iniciado",
                "🎵 Reproductor Definitivo 008 iniciado correctamente"
            )

        except Exception as e:
            messagebox.showerror("Error", f"Error iniciando reproductor: {e}")

    def show_documentation(self):
        """Mostrar documentación"""
        doc_file = "Documentacion_ReproductorDefinitivo008.md"
        if os.path.exists(doc_file):
            try:
                if sys.platform.startswith('win'):
                    os.startfile(doc_file)
                else:
                    subprocess.run(['open' if sys.platform == 'darwin' else 'xdg-open', doc_file])
            except:
                messagebox.showinfo(
                    "Documentación",
                    f"📖 Abrir manualmente: {doc_file}"
                )
        else:
            messagebox.showinfo(
                "Documentación",
                "📖 La documentación incluye:\n\n"
                "• Guía completa de instalación\n"
                "• Manual de uso detallado\n"
                "• Solución de problemas\n"
                "• Configuraciones recomendadas\n\n"
                "Busca el archivo: Documentacion_ReproductorDefinitivo008.md"
            )

    def launch_converter(self):
        """Lanzar convertidor MP4 a WAV"""
        if os.path.exists("ConvertidorMP3aWAV.py"):
            subprocess.Popen([sys.executable, "ConvertidorMP3aWAV.py"])
        else:
            messagebox.showinfo(
                "Convertidor",
                "🔄 Convertir archivos a WAV usando ffmpeg:\n\n"
                "Comando manual:\n"
                "C:\\ffmpeg\\bin\\ffmpeg.exe -i archivo.mp4 archivo.wav"
            )

    def launch_wav_test(self):
        """Lanzar prueba de carga WAV"""
        if os.path.exists("PruebaCargaWAV.py"):
            subprocess.Popen([sys.executable, "PruebaCargaWAV.py"])
        else:
            messagebox.showinfo("Prueba WAV", "Archivo PruebaCargaWAV.py no encontrado")

    def launch_audio_confirm(self):
        """Lanzar audio de confirmación"""
        if os.path.exists("GenerarAudioConfirmacion.py"):
            subprocess.Popen([sys.executable, "GenerarAudioConfirmacion.py"])
        else:
            messagebox.showinfo("Audio", "Archivo GenerarAudioConfirmacion.py no encontrado")

    def clean_temp_files(self):
        """Limpiar archivos temporales"""
        try:
            temp_folders = ["SegmentosTemp", "AudiosYouTube"]
            cleaned = 0

            for folder in temp_folders:
                if os.path.exists(folder):
                    for file in os.listdir(folder):
                        if file.startswith("seg_"):
                            file_path = os.path.join(folder, file)
                            if os.path.isfile(file_path):
                                os.remove(file_path)
                                cleaned += 1

            messagebox.showinfo(
                "Limpieza Completada",
                f"🧹 Se limpiaron {cleaned} archivos temporales"
            )

        except Exception as e:
            messagebox.showerror("Error", f"Error limpiando archivos: {e}")

    def install_dependencies(self):
        """Instalar dependencias del sistema"""
        response = messagebox.askyesno(
            "Instalar Dependencias",
            "🔧 INSTALACIÓN DE DEPENDENCIAS\n\n"
            "Se instalarán:\n"
            "• pygame (reproductor de audio)\n"
            "• yt-dlp (descarga de YouTube)\n\n"
            "⚠️ Nota: ffmpeg debe instalarse manualmente\n\n"
            "¿Continuar?"
        )

        if response:
            def install_thread():
                try:
                    commands = [
                        [sys.executable, "-m", "pip", "install", "pygame"],
                        [sys.executable, "-m", "pip", "install", "yt-dlp"]
                    ]

                    for cmd in commands:
                        subprocess.run(cmd, check=True)

                    self.root.after(0, lambda: messagebox.showinfo(
                        "Instalación Completada",
                        "✅ Dependencias instaladas correctamente\n\n"
                        "⚠️ Recuerda instalar ffmpeg manualmente:\n"
                        "C:\\ffmpeg\\bin\\ffmpeg.exe"
                    ))

                    # Actualizar interfaz
                    self.root.after(0, lambda: self.refresh_interface())

                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror(
                        "Error de Instalación",
                        f"Error instalando dependencias: {e}"
                    ))

            threading.Thread(target=install_thread, daemon=True).start()

    def verify_system(self):
        """Verificar estado completo del sistema"""
        status = self.check_dependencies_status()

        report = "🔍 REPORTE DEL SISTEMA\n\n"
        all_ok = True

        for dep, ok in status.items():
            icon = "✅" if ok else "❌"
            report += f"{icon} {dep}\n"
            if not ok:
                all_ok = False

        if all_ok:
            report += "\n🎉 ¡Sistema completamente funcional!"
        else:
            report += "\n⚠️ Algunos componentes necesitan atención"

        messagebox.showinfo("Verificación del Sistema", report)

    def open_youtube_folder(self):
        """Abrir carpeta de archivos de YouTube"""
        folder = "AudiosYouTube"
        if os.path.exists(folder):
            try:
                if sys.platform.startswith('win'):
                    os.startfile(folder)
                else:
                    subprocess.run(['open' if sys.platform == 'darwin' else 'xdg-open', folder])
            except:
                messagebox.showinfo("Carpeta", f"📂 Abrir manualmente: {folder}")
        else:
            messagebox.showinfo(
                "Carpeta YouTube",
                "📂 La carpeta AudiosYouTube se creará automáticamente\n"
                "cuando descargues el primer video de YouTube."
            )

    def show_help(self):
        """Mostrar ayuda y soporte"""
        help_text = """
❓ AYUDA Y SOPORTE - REPRODUCTOR 008

🎯 FUNCIÓN PRINCIPAL:
Reproductor de audio especializado en aprendizaje de idiomas
con repeticiones automáticas inteligentes.

🚀 INICIO RÁPIDO:
1. Instalar dependencias (botón disponible)
2. Iniciar Reproductor 008
3. Cargar archivo WAV o descargar de YouTube
4. Configurar intervalos y repeticiones
5. ¡Comenzar a aprender!

🔧 REQUISITOS:
• Python 3.8+
• pygame
• yt-dlp
• ffmpeg en C:\\ffmpeg\\bin\\ffmpeg.exe

📖 DOCUMENTACIÓN COMPLETA:
Ver archivo: Documentacion_ReproductorDefinitivo008.md

🆘 SOPORTE:
• Verificar sistema con el botón correspondiente
• Consultar documentación detallada
• Revisar logs en la consola
"""

        help_window = tk.Toplevel(self.root)
        help_window.title("❓ Ayuda - Reproductor 008")
        help_window.geometry("500x600")
        help_window.configure(bg='#0d1117')

        text_widget = tk.Text(
            help_window,
            wrap=tk.WORD,
            bg='#1a1a1a',
            fg='white',
            font=('Arial', 10),
            relief=tk.FLAT,
            padx=20,
            pady=20
        )
        text_widget.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        text_widget.insert(1.0, help_text)
        text_widget.config(state=tk.DISABLED)

    def refresh_interface(self):
        """Refrescar la interfaz completa"""
        self.root.destroy()
        self.__init__()
        self.run()

    def run(self):
        """Ejecutar la aplicación"""
        self.root.mainloop()

def main():
    """Función principal"""
    print("🎵 Iniciando Centro de Control - Reproductor Definitivo 008...")
    print("📅", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 60)

    try:
        app = MainLauncher008()
        app.run()
    except KeyboardInterrupt:
        print("\n👋 ¡Hasta pronto!")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nPuedes ejecutar directamente:")
        print("python ReproductorDefinitivo008.py")

if __name__ == "__main__":
    main()