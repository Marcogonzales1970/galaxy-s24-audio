"""
ECOSISTEMA EDUCATIVO - LAUNCHER PRINCIPAL
=========================================
Centro de Control Principal del Sistema de Aprendizaje Inteligente

Autor: Claude Code
Versión: 1.0.0
Fecha: 2025

DESCRIPCIÓN:
Este launcher es el punto de entrada principal al ecosistema educativo más avanzado.
Desde aquí puedes acceder a todos los módulos, configurar el sistema y monitorear tu progreso.

MÓDULOS INCLUIDOS:
- Reproductores de Audio Inteligentes
- Sistema de IA y Análisis
- Herramientas de Descarga y Conversión
- Dashboard Interactivo
- Sistema de Recomendaciones
- Y mucho más...
"""

import os
import sys
import json
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import webbrowser


class MainLauncher:
    def __init__(self):
        self.root = tk.Tk()
        self.modules = self.load_modules_config()
        self.running_processes = {}
        self.setup_ui()
        self.check_dependencies()

    def load_modules_config(self):
        """Configuración de todos los módulos del ecosistema"""
        return {
            "reproductores": {
                "title": "🎵 Reproductores de Audio",
                "modules": [
                    {
                        "name": "Reproductor para Idiomas",
                        "file": "ReproductorAudioAvanzado.py",
                        "description": "Reproductor especializado con evaluación de pronunciación",
                        "icon": "🎯",
                        "status": "ready"
                    },
                    {
                        "name": "Reproductor Educativo General",
                        "file": "ReproductorEducativoGeneral.py",
                        "description": "Reproductor flexible para cualquier materia de estudio",
                        "icon": "📚",
                        "status": "ready"
                    }
                ]
            },
            "ia_analisis": {
                "title": "🤖 Inteligencia Artificial",
                "modules": [
                    {
                        "name": "Análisis de Contenido IA",
                        "file": "AIContentAnalyzer.py",
                        "description": "Análisis automático inteligente de contenido educativo",
                        "icon": "🔍",
                        "status": "ready"
                    },
                    {
                        "name": "Sistema de Recomendaciones",
                        "file": "AIRecommendationSystem.py",
                        "description": "Recomendaciones personalizadas con machine learning",
                        "icon": "🎯",
                        "status": "ready"
                    }
                ]
            },
            "herramientas": {
                "title": "🛠️ Herramientas Especializadas",
                "modules": [
                    {
                        "name": "Generador de Subtítulos",
                        "file": "SubtitleGenerator.py",
                        "description": "Generación automática de subtítulos con IA",
                        "icon": "📝",
                        "status": "ready"
                    },
                    {
                        "name": "Sistema de Descarga",
                        "file": "DownloadSystem.py",
                        "description": "Descarga directa de YouTube, Spotify y más",
                        "icon": "📥",
                        "status": "ready"
                    },
                    {
                        "name": "APIs Educativas",
                        "file": "EducationalAPIs.py",
                        "description": "Integración con plataformas educativas",
                        "icon": "🌐",
                        "status": "ready"
                    }
                ]
            },
            "sistemas": {
                "title": "⚙️ Sistemas de Integración",
                "modules": [
                    {
                        "name": "Sincronización en la Nube",
                        "file": "CloudSync.py",
                        "description": "Backup automático en Google Drive y Dropbox",
                        "icon": "☁️",
                        "status": "ready"
                    },
                    {
                        "name": "Reconocimiento de Voz",
                        "file": "VoiceRecognition.py",
                        "description": "Evaluación avanzada de pronunciación",
                        "icon": "🎤",
                        "status": "ready"
                    },
                    {
                        "name": "Sistema de Traducción",
                        "file": "TranslationSystem.py",
                        "description": "Traducción multi-servicio con 5 APIs",
                        "icon": "🌍",
                        "status": "ready"
                    },
                    {
                        "name": "Exportación a Anki",
                        "file": "AnkiExport.py",
                        "description": "Creación automática de tarjetas de memoria",
                        "icon": "🧠",
                        "status": "ready"
                    },
                    {
                        "name": "Sistema de Temas",
                        "file": "ThemeSystem.py",
                        "description": "Personalización avanzada de la interfaz",
                        "icon": "🎨",
                        "status": "ready"
                    }
                ]
            },
            "dashboard": {
                "title": "📊 Control y Análisis",
                "modules": [
                    {
                        "name": "Dashboard Interactivo",
                        "file": "InteractiveDashboard.py",
                        "description": "Centro de control con métricas en tiempo real",
                        "icon": "📈",
                        "status": "ready"
                    }
                ]
            }
        }

    def setup_ui(self):
        """Configura la interfaz principal del launcher"""
        self.root.title("🚀 Ecosistema Educativo - Centro de Control Principal")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2b2b2b')

        # Aplicar tema oscuro
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TFrame', background='#2b2b2b')
        style.configure('TLabel', background='#2b2b2b', foreground='white')
        style.configure('TButton', background='#404040', foreground='white')

        # Header principal
        self.create_header()

        # Panel principal con pestañas
        self.create_main_panel()

        # Panel de estado y acciones rápidas
        self.create_status_panel()

        # Footer con información
        self.create_footer()

    def create_header(self):
        """Crea el header principal"""
        header_frame = tk.Frame(self.root, bg='#1a1a1a', height=80)
        header_frame.pack(fill=tk.X, pady=(0,10))
        header_frame.pack_propagate(False)

        # Logo y título
        title_frame = tk.Frame(header_frame, bg='#1a1a1a')
        title_frame.pack(side=tk.LEFT, padx=20, pady=15)

        title_label = tk.Label(title_frame, text="🚀 ECOSISTEMA EDUCATIVO",
                              font=('Arial', 18, 'bold'), fg='#4CAF50', bg='#1a1a1a')
        title_label.pack()

        subtitle_label = tk.Label(title_frame, text="Sistema de Aprendizaje Inteligente v1.0",
                                 font=('Arial', 10), fg='#888888', bg='#1a1a1a')
        subtitle_label.pack()

        # Acciones rápidas
        actions_frame = tk.Frame(header_frame, bg='#1a1a1a')
        actions_frame.pack(side=tk.RIGHT, padx=20, pady=15)

        quick_buttons = [
            ("📚 Estudiar Ahora", self.quick_study, '#4CAF50'),
            ("📊 Ver Progreso", self.show_dashboard, '#2196F3'),
            ("⚙️ Configurar", self.show_settings, '#FF9800'),
            ("❓ Ayuda", self.show_help, '#9C27B0')
        ]

        for text, command, color in quick_buttons:
            btn = tk.Button(actions_frame, text=text, command=command,
                           bg=color, fg='white', font=('Arial', 9, 'bold'),
                           relief=tk.FLAT, padx=15, pady=5)
            btn.pack(side=tk.LEFT, padx=5)

    def create_main_panel(self):
        """Crea el panel principal con las categorías de módulos"""
        main_frame = tk.Frame(self.root, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20)

        # Crear notebook para las categorías
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Crear pestañas para cada categoría
        for category_key, category_data in self.modules.items():
            tab_frame = ttk.Frame(self.notebook)
            self.notebook.add(tab_frame, text=category_data["title"])
            self.create_modules_grid(tab_frame, category_data["modules"])

    def create_modules_grid(self, parent, modules):
        """Crea la grilla de módulos para una categoría"""
        # Frame contenedor con scroll
        canvas = tk.Canvas(parent, bg='#2b2b2b', highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#2b2b2b')

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Grid de módulos
        columns = 2
        for i, module in enumerate(modules):
            row = i // columns
            col = i % columns
            self.create_module_card(scrollable_frame, module, row, col)

        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")

    def create_module_card(self, parent, module, row, col):
        """Crea una tarjeta para un módulo específico"""
        # Frame de la tarjeta
        card_frame = tk.Frame(parent, bg='#404040', relief=tk.RAISED, bd=2)
        card_frame.grid(row=row, column=col, padx=10, pady=10, sticky='ew', ipadx=10, ipady=10)

        # Configurar peso de columnas
        parent.grid_columnconfigure(col, weight=1)

        # Header de la tarjeta
        header_frame = tk.Frame(card_frame, bg='#404040')
        header_frame.pack(fill=tk.X, pady=(0,10))

        # Icono y estado
        icon_label = tk.Label(header_frame, text=module["icon"], font=('Arial', 24),
                             bg='#404040', fg='white')
        icon_label.pack(side=tk.LEFT)

        status_color = '#4CAF50' if module["status"] == "ready" else '#FF9800'
        status_label = tk.Label(header_frame, text="●", font=('Arial', 16),
                               fg=status_color, bg='#404040')
        status_label.pack(side=tk.RIGHT)

        # Título del módulo
        title_label = tk.Label(card_frame, text=module["name"], font=('Arial', 12, 'bold'),
                              bg='#404040', fg='white', wraplength=200)
        title_label.pack(pady=(0,5))

        # Descripción
        desc_label = tk.Label(card_frame, text=module["description"], font=('Arial', 9),
                             bg='#404040', fg='#CCCCCC', wraplength=250, justify=tk.LEFT)
        desc_label.pack(pady=(0,10))

        # Botones de acción
        buttons_frame = tk.Frame(card_frame, bg='#404040')
        buttons_frame.pack(fill=tk.X)

        # Botón principal (Abrir)
        open_btn = tk.Button(buttons_frame, text="🚀 Abrir",
                            command=lambda: self.launch_module(module),
                            bg='#4CAF50', fg='white', font=('Arial', 9, 'bold'),
                            relief=tk.FLAT, padx=20, pady=5)
        open_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,5))

        # Botón secundario (Info)
        info_btn = tk.Button(buttons_frame, text="ℹ️",
                            command=lambda: self.show_module_info(module),
                            bg='#2196F3', fg='white', font=('Arial', 9, 'bold'),
                            relief=tk.FLAT, width=3, pady=5)
        info_btn.pack(side=tk.RIGHT)

    def create_status_panel(self):
        """Crea el panel de estado y procesos activos"""
        status_frame = tk.Frame(self.root, bg='#1a1a1a', height=100)
        status_frame.pack(fill=tk.X, pady=10)
        status_frame.pack_propagate(False)

        # Título del panel
        status_title = tk.Label(status_frame, text="📊 Estado del Sistema",
                               font=('Arial', 12, 'bold'), fg='white', bg='#1a1a1a')
        status_title.pack(pady=(10,5))

        # Frame para indicadores
        indicators_frame = tk.Frame(status_frame, bg='#1a1a1a')
        indicators_frame.pack(fill=tk.X, padx=20)

        # Indicadores de estado
        self.create_status_indicators(indicators_frame)

        # Lista de procesos activos
        processes_frame = tk.Frame(status_frame, bg='#1a1a1a')
        processes_frame.pack(fill=tk.X, padx=20, pady=(5,10))

        self.processes_label = tk.Label(processes_frame, text="Procesos activos: 0",
                                       font=('Arial', 9), fg='#888888', bg='#1a1a1a')
        self.processes_label.pack(side=tk.LEFT)

        # Botón para ver todos los procesos
        view_processes_btn = tk.Button(processes_frame, text="Ver Todos",
                                      command=self.show_all_processes,
                                      bg='#555555', fg='white', font=('Arial', 8),
                                      relief=tk.FLAT, padx=10, pady=2)
        view_processes_btn.pack(side=tk.RIGHT)

    def create_status_indicators(self, parent):
        """Crea indicadores de estado del sistema"""
        indicators = [
            ("Dependencias", self.check_dependencies_status(), "📦"),
            ("Configuración", self.check_config_status(), "⚙️"),
            ("Conectividad", self.check_connectivity_status(), "🌐"),
            ("Almacenamiento", self.check_storage_status(), "💾")
        ]

        for name, status, icon in indicators:
            indicator_frame = tk.Frame(parent, bg='#333333', relief=tk.RAISED, bd=1)
            indicator_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, pady=5)

            icon_label = tk.Label(indicator_frame, text=icon, font=('Arial', 12),
                                 bg='#333333', fg='white')
            icon_label.pack(side=tk.LEFT, padx=5)

            name_label = tk.Label(indicator_frame, text=name, font=('Arial', 9, 'bold'),
                                 bg='#333333', fg='white')
            name_label.pack(side=tk.LEFT, padx=(0,5))

            status_color = '#4CAF50' if status else '#F44336'
            status_label = tk.Label(indicator_frame, text="●", font=('Arial', 12),
                                   fg=status_color, bg='#333333')
            status_label.pack(side=tk.RIGHT, padx=5)

    def create_footer(self):
        """Crea el footer con información del sistema"""
        footer_frame = tk.Frame(self.root, bg='#1a1a1a', height=40)
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
        footer_frame.pack_propagate(False)

        # Información del sistema
        info_text = f"Ecosistema Educativo v1.0 | Python {sys.version.split()[0]} | {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        info_label = tk.Label(footer_frame, text=info_text, font=('Arial', 8),
                             fg='#888888', bg='#1a1a1a')
        info_label.pack(side=tk.LEFT, padx=20, pady=10)

        # Enlaces útiles
        links_frame = tk.Frame(footer_frame, bg='#1a1a1a')
        links_frame.pack(side=tk.RIGHT, padx=20, pady=10)

        github_btn = tk.Button(links_frame, text="📚 Documentación",
                              command=self.open_documentation,
                              bg='#555555', fg='white', font=('Arial', 8),
                              relief=tk.FLAT, padx=10, pady=2)
        github_btn.pack(side=tk.LEFT, padx=5)

    def launch_module(self, module):
        """Lanza un módulo específico"""
        try:
            file_path = module["file"]

            # Verificar que el archivo existe
            if not os.path.exists(file_path):
                messagebox.showerror("Error", f"No se encontró el archivo: {file_path}")
                return

            # Lanzar el proceso
            process = subprocess.Popen([sys.executable, file_path],
                                     creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)

            # Guardar referencia del proceso
            self.running_processes[module["name"]] = {
                "process": process,
                "file": file_path,
                "start_time": datetime.now()
            }

            # Actualizar contador de procesos
            self.update_processes_count()

            # Mostrar notificación
            self.show_notification(f"✅ {module['name']} iniciado correctamente")

        except Exception as e:
            messagebox.showerror("Error", f"Error al iniciar {module['name']}:\n{str(e)}")

    def show_module_info(self, module):
        """Muestra información detallada de un módulo"""
        info_window = tk.Toplevel(self.root)
        info_window.title(f"Información - {module['name']}")
        info_window.geometry("500x400")
        info_window.configure(bg='#2b2b2b')

        # Título
        title_label = tk.Label(info_window, text=f"{module['icon']} {module['name']}",
                              font=('Arial', 16, 'bold'), fg='white', bg='#2b2b2b')
        title_label.pack(pady=20)

        # Información detallada
        info_text = f"""DESCRIPCIÓN:
{module['description']}

ARCHIVO:
{module['file']}

ESTADO:
{'✅ Listo para usar' if module['status'] == 'ready' else '⚠️ En desarrollo'}

CARACTERÍSTICAS PRINCIPALES:
{self.get_module_features(module['file'])}

REQUISITOS:
{self.get_module_requirements(module['file'])}
"""

        text_widget = tk.Text(info_window, wrap=tk.WORD, bg='#404040', fg='white',
                             font=('Arial', 10), relief=tk.FLAT, padx=20, pady=20)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        text_widget.insert(1.0, info_text)
        text_widget.config(state=tk.DISABLED)

        # Botón cerrar
        close_btn = tk.Button(info_window, text="Cerrar", command=info_window.destroy,
                             bg='#555555', fg='white', font=('Arial', 10, 'bold'),
                             relief=tk.FLAT, padx=20, pady=5)
        close_btn.pack(pady=(0,20))

    def get_module_features(self, filename):
        """Obtiene las características principales de un módulo"""
        features_map = {
            "ReproductorAudioAvanzado.py": "• Evaluación de pronunciación\n• Repetición automática\n• Análisis de progreso\n• Integración con IA",
            "ReproductorEducativoGeneral.py": "• Configuración flexible\n• Múltiples formatos\n• Sesiones personalizadas\n• Bookmarks inteligentes",
            "AIContentAnalyzer.py": "• Análisis automático\n• Transcripción con IA\n• Evaluación de dificultad\n• Extracción de conceptos",
            "AIRecommendationSystem.py": "• ML personalizado\n• Múltiples algoritmos\n• Análisis predictivo\n• Experimentos A/B",
            "SubtitleGenerator.py": "• Generación automática\n• Múltiples idiomas\n• Sincronización precisa\n• Traducción integrada",
            "DownloadSystem.py": "• YouTube/Spotify\n• Conversión de formatos\n• Descarga en lotes\n• Gestión de calidad",
            "InteractiveDashboard.py": "• Métricas en tiempo real\n• Análisis avanzado\n• Visualizaciones\n• Control centralizado",
        }
        return features_map.get(filename, "• Funcionalidad especializada\n• Interfaz intuitiva\n• Configuración avanzada")

    def get_module_requirements(self, filename):
        """Obtiene los requisitos de un módulo"""
        if "AI" in filename:
            return "• OpenAI API (opcional)\n• Modelos de ML\n• Conexión a internet"
        elif "Download" in filename:
            return "• yt-dlp instalado\n• FFmpeg configurado\n• Conexión a internet"
        elif "Cloud" in filename:
            return "• APIs de Google/Dropbox\n• Conexión a internet\n• Espacio en la nube"
        else:
            return "• Python 3.8+\n• Dependencias en requirements.txt\n• Audio system"

    def quick_study(self):
        """Acción rápida para comenzar a estudiar"""
        # Buscar el reproductor principal
        for category in self.modules.values():
            for module in category["modules"]:
                if "ReproductorAudioAvanzado.py" in module["file"]:
                    self.launch_module(module)
                    return

    def show_dashboard(self):
        """Muestra el dashboard principal"""
        # Buscar el dashboard
        for category in self.modules.values():
            for module in category["modules"]:
                if "InteractiveDashboard.py" in module["file"]:
                    self.launch_module(module)
                    return

    def show_settings(self):
        """Muestra ventana de configuración global"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("⚙️ Configuración Global")
        settings_window.geometry("600x500")
        settings_window.configure(bg='#2b2b2b')

        # Configuraciones globales
        self.create_global_settings(settings_window)

    def create_global_settings(self, parent):
        """Crea panel de configuraciones globales"""
        # Notebook para diferentes categorías de configuración
        settings_notebook = ttk.Notebook(parent)
        settings_notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Pestaña General
        general_frame = ttk.Frame(settings_notebook)
        settings_notebook.add(general_frame, text="General")

        # Configuraciones generales
        tk.Label(general_frame, text="Configuraciones del Sistema",
                font=('Arial', 12, 'bold')).pack(pady=10)

        # Auto-inicio
        self.auto_start_var = tk.BooleanVar(value=True)
        tk.Checkbutton(general_frame, text="Iniciar automáticamente con Windows",
                      variable=self.auto_start_var).pack(anchor=tk.W, padx=20, pady=5)

        # Notificaciones
        self.notifications_var = tk.BooleanVar(value=True)
        tk.Checkbutton(general_frame, text="Mostrar notificaciones del sistema",
                      variable=self.notifications_var).pack(anchor=tk.W, padx=20, pady=5)

        # Actualizaciones automáticas
        self.auto_update_var = tk.BooleanVar(value=False)
        tk.Checkbutton(general_frame, text="Buscar actualizaciones automáticamente",
                      variable=self.auto_update_var).pack(anchor=tk.W, padx=20, pady=5)

        # Botones de configuración
        buttons_frame = tk.Frame(parent, bg='#2b2b2b')
        buttons_frame.pack(fill=tk.X, padx=20, pady=20)

        tk.Button(buttons_frame, text="Guardar", command=self.save_global_settings,
                 bg='#4CAF50', fg='white', font=('Arial', 10, 'bold'),
                 relief=tk.FLAT, padx=20, pady=5).pack(side=tk.LEFT, padx=5)

        tk.Button(buttons_frame, text="Cancelar", command=parent.destroy,
                 bg='#555555', fg='white', font=('Arial', 10, 'bold'),
                 relief=tk.FLAT, padx=20, pady=5).pack(side=tk.LEFT, padx=5)

    def save_global_settings(self):
        """Guarda configuraciones globales"""
        settings = {
            "auto_start": self.auto_start_var.get(),
            "notifications": self.notifications_var.get(),
            "auto_update": self.auto_update_var.get(),
            "last_updated": datetime.now().isoformat()
        }

        try:
            with open("launcher_config.json", "w", encoding="utf-8") as f:
                json.dump(settings, f, indent=4, ensure_ascii=False)

            self.show_notification("✅ Configuración guardada correctamente")
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando configuración: {e}")

    def show_help(self):
        """Muestra la ayuda del sistema"""
        help_window = tk.Toplevel(self.root)
        help_window.title("❓ Ayuda del Sistema")
        help_window.geometry("700x600")
        help_window.configure(bg='#2b2b2b')

        # Crear ayuda completa
        self.create_help_content(help_window)

    def create_help_content(self, parent):
        """Crea el contenido de ayuda"""
        # Título
        title_label = tk.Label(parent, text="📚 GUÍA RÁPIDA DEL ECOSISTEMA EDUCATIVO",
                              font=('Arial', 16, 'bold'), fg='#4CAF50', bg='#2b2b2b')
        title_label.pack(pady=20)

        # Contenido de ayuda
        help_text = """
🚀 BIENVENIDO AL ECOSISTEMA EDUCATIVO MÁS AVANZADO

Este sistema integra múltiples herramientas de IA para optimizar tu aprendizaje:

📱 MÓDULOS PRINCIPALES:
======================

🎵 REPRODUCTORES DE AUDIO:
• Reproductor para Idiomas: Evaluación de pronunciación con IA
• Reproductor Educativo: Flexible para cualquier materia

🤖 INTELIGENCIA ARTIFICIAL:
• Análisis de Contenido: Analiza automáticamente tu material de estudio
• Recomendaciones: Sugiere contenido personalizado con ML

🛠️ HERRAMIENTAS:
• Generador de Subtítulos: Crea subtítulos automáticamente
• Sistema de Descarga: Descarga de YouTube, Spotify y más
• APIs Educativas: Conecta con plataformas educativas

⚙️ SISTEMAS:
• Sincronización en la Nube: Backup automático
• Reconocimiento de Voz: Evaluación de pronunciación
• Traducción: 5 servicios de traducción integrados
• Exportación a Anki: Crea tarjetas de memoria automáticamente

📊 DASHBOARD:
• Control centralizado con métricas en tiempo real

🎯 CÓMO EMPEZAR:
===============

1. 📚 ESTUDIAR AHORA: Usa el botón verde para comenzar inmediatamente
2. 📊 VER PROGRESO: Abre el dashboard para ver tus estadísticas
3. ⚙️ CONFIGURAR: Personaliza el sistema según tus necesidades
4. 🚀 ABRIR MÓDULOS: Haz clic en cualquier tarjeta para usar ese módulo

💡 CONSEJOS:
============

• Cada módulo funciona independientemente
• Todos los datos se sincronizan automáticamente
• El sistema aprende de tu uso para mejorar las recomendaciones
• Puedes usar múltiples módulos simultáneamente

🔧 SOPORTE:
===========

• Documentación completa disponible en línea
• Cada módulo tiene su propia ayuda integrada
• Sistema de notificaciones para actualizaciones
"""

        # Widget de texto con scroll
        text_frame = tk.Frame(parent, bg='#2b2b2b')
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        text_widget = tk.Text(text_frame, wrap=tk.WORD, bg='#404040', fg='white',
                             font=('Arial', 10), relief=tk.FLAT, padx=15, pady=15)

        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)

        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        text_widget.insert(1.0, help_text)
        text_widget.config(state=tk.DISABLED)

    def check_dependencies(self):
        """Verifica las dependencias del sistema"""
        threading.Thread(target=self.async_dependency_check, daemon=True).start()

    def async_dependency_check(self):
        """Verificación asíncrona de dependencias"""
        try:
            # Lista de dependencias críticas
            critical_deps = [
                'tkinter', 'pygame', 'pydub', 'numpy', 'matplotlib',
                'sqlite3', 'json', 'threading', 'subprocess'
            ]

            missing_deps = []
            for dep in critical_deps:
                try:
                    __import__(dep)
                except ImportError:
                    missing_deps.append(dep)

            if missing_deps:
                self.root.after(0, lambda: self.show_dependency_warning(missing_deps))
            else:
                self.root.after(0, lambda: self.show_notification("✅ Todas las dependencias están disponibles"))

        except Exception as e:
            print(f"Error verificando dependencias: {e}")

    def show_dependency_warning(self, missing_deps):
        """Muestra advertencia de dependencias faltantes"""
        deps_str = ", ".join(missing_deps)
        messagebox.showwarning("Dependencias Faltantes",
                              f"Las siguientes dependencias no están disponibles:\n{deps_str}\n\n"
                              f"Ejecuta: pip install -r requirements.txt")

    def check_dependencies_status(self):
        """Verifica estado de dependencias críticas"""
        try:
            import pygame, pydub, numpy, matplotlib
            return True
        except ImportError:
            return False

    def check_config_status(self):
        """Verifica estado de configuración"""
        return os.path.exists("launcher_config.json")

    def check_connectivity_status(self):
        """Verifica conectividad (simulado)"""
        return True  # Simplificado para el launcher

    def check_storage_status(self):
        """Verifica estado de almacenamiento"""
        try:
            import psutil
            disk_usage = psutil.disk_usage('/')
            free_space_gb = disk_usage.free / (1024**3)
            return free_space_gb > 1.0  # Al menos 1GB libre
        except:
            return True  # Asumir OK si no se puede verificar

    def update_processes_count(self):
        """Actualiza el contador de procesos activos"""
        # Limpiar procesos terminados
        self.clean_finished_processes()

        count = len(self.running_processes)
        self.processes_label.config(text=f"Procesos activos: {count}")

    def clean_finished_processes(self):
        """Limpia procesos que han terminado"""
        finished = []
        for name, data in self.running_processes.items():
            if data["process"].poll() is not None:  # Proceso terminado
                finished.append(name)

        for name in finished:
            del self.running_processes[name]

    def show_all_processes(self):
        """Muestra ventana con todos los procesos activos"""
        self.clean_finished_processes()

        if not self.running_processes:
            messagebox.showinfo("Procesos", "No hay procesos activos")
            return

        processes_window = tk.Toplevel(self.root)
        processes_window.title("📊 Procesos Activos")
        processes_window.geometry("600x400")
        processes_window.configure(bg='#2b2b2b')

        # Lista de procesos
        listbox = tk.Listbox(processes_window, bg='#404040', fg='white',
                            font=('Arial', 10), selectmode=tk.SINGLE)
        listbox.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        for name, data in self.running_processes.items():
            runtime = datetime.now() - data["start_time"]
            runtime_str = str(runtime).split('.')[0]  # Sin microsegundos
            listbox.insert(tk.END, f"{name} - {data['file']} (Tiempo: {runtime_str})")

        # Botón para terminar proceso seleccionado
        kill_btn = tk.Button(processes_window, text="🛑 Terminar Proceso Seleccionado",
                            command=lambda: self.kill_selected_process(listbox, processes_window),
                            bg='#F44336', fg='white', font=('Arial', 10, 'bold'),
                            relief=tk.FLAT, padx=20, pady=5)
        kill_btn.pack(pady=(0,20))

    def kill_selected_process(self, listbox, window):
        """Termina el proceso seleccionado"""
        selection = listbox.curselection()
        if not selection:
            messagebox.showwarning("Selección", "Seleccione un proceso para terminar")
            return

        index = selection[0]
        process_names = list(self.running_processes.keys())

        if index < len(process_names):
            process_name = process_names[index]

            if messagebox.askyesno("Confirmar", f"¿Terminar el proceso '{process_name}'?"):
                try:
                    self.running_processes[process_name]["process"].terminate()
                    del self.running_processes[process_name]

                    self.update_processes_count()
                    window.destroy()
                    self.show_notification(f"🛑 Proceso '{process_name}' terminado")

                except Exception as e:
                    messagebox.showerror("Error", f"Error terminando proceso: {e}")

    def show_notification(self, message):
        """Muestra notificación temporal"""
        # Crear ventana de notificación
        notification = tk.Toplevel(self.root)
        notification.title("Notificación")
        notification.geometry("400x100")
        notification.configure(bg='#4CAF50')

        # Centrar en pantalla
        notification.transient(self.root)
        notification.grab_set()

        # Mensaje
        label = tk.Label(notification, text=message, font=('Arial', 11, 'bold'),
                        bg='#4CAF50', fg='white', wraplength=350)
        label.pack(expand=True)

        # Auto-cerrar después de 3 segundos
        notification.after(3000, notification.destroy)

    def open_documentation(self):
        """Abre la documentación en el navegador"""
        # Por ahora mostrar información local
        messagebox.showinfo("Documentación",
                          "📚 Documentación del Ecosistema Educativo\n\n"
                          "• Cada módulo incluye ayuda integrada\n"
                          "• Usa el botón ❓ Ayuda para guías detalladas\n"
                          "• Consulta los tooltips en cada interfaz\n"
                          "• Documentación completa disponible pronto")

    def on_closing(self):
        """Maneja el cierre de la aplicación"""
        if self.running_processes:
            if messagebox.askyesno("Salir",
                                  f"Hay {len(self.running_processes)} procesos activos.\n"
                                  "¿Deseas terminarlos antes de salir?"):
                for name, data in self.running_processes.items():
                    try:
                        data["process"].terminate()
                    except:
                        pass

        self.root.destroy()

    def run(self):
        """Ejecuta el launcher principal"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()


def main():
    """Función principal"""
    try:
        # Verificar Python version
        if sys.version_info < (3, 8):
            messagebox.showerror("Error", "Se requiere Python 3.8 o superior")
            return

        # Crear y ejecutar launcher
        launcher = MainLauncher()
        launcher.run()

    except Exception as e:
        messagebox.showerror("Error Fatal", f"Error iniciando el launcher:\n{str(e)}")


if __name__ == "__main__":
    main()