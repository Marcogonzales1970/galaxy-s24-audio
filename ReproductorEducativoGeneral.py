import pygame
import time
import os
import json
import random
import threading
import wave
import pyaudio
from datetime import datetime, timedelta
from tkinter import filedialog, messagebox, simpledialog
import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from pydub import AudioSegment
from pydub.effects import normalize
import sqlite3

class ReproductorEducativoGeneral:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("📚 Reproductor Educativo Universal")
        self.root.geometry("1400x900")
        self.root.configure(bg='#f0f8ff')

        # Variables de control de audio
        self.archivo_audio = None
        self.audio_segment = None
        self.duracion_total = 0
        self.posicion_actual = 0
        self.reproduciendo = False
        self.pausado = False
        self.grabando = False
        self.hilo_reproduccion = None

        # Variables de configuración flexible
        self.velocidad = tk.DoubleVar(value=1.0)
        self.intervalo_segundos = tk.IntVar(value=30)  # Más corto por defecto para estudio general
        self.repeticiones = tk.IntVar(value=1)  # Menos repeticiones por defecto
        self.volumen = tk.DoubleVar(value=0.8)

        # Variables de estudio
        self.modo_estudio_activo = tk.BooleanVar(value=False)
        self.temporizador_estudio = tk.IntVar(value=25)  # Técnica Pomodoro
        self.temporizador_descanso = tk.IntVar(value=5)
        self.auto_pausa = tk.BooleanVar(value=False)
        self.dificultad_contenido = tk.StringVar(value="Media")

        # Sistema de notas y marcadores
        self.notas_archivo = {}
        self.marcadores_categorizados = {}
        self.categorias_marcadores = ["Importante", "Revisar", "Difícil", "Completado", "Pregunta"]

        # Sistema de sesiones
        self.sesion_actual = None
        self.objetivo_sesion = ""
        self.tiempo_inicio_sesion = None
        self.tiempo_objetivo = tk.IntVar(value=30)  # minutos

        # Biblioteca de archivos
        self.biblioteca = {}
        self.materias = ["Matemáticas", "Ciencias", "Historia", "Literatura", "Idiomas", "Programación", "Otros"]
        self.materia_actual = tk.StringVar(value="Otros")

        # Base de datos para progreso
        self.init_database()

        # Inicializar pygame
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=1024)
        pygame.mixer.init()

        self.cargar_configuracion()
        self.crear_interfaz()
        self.configurar_atajos()

    def init_database(self):
        self.conn = sqlite3.connect('estudio_progreso.db')
        cursor = self.conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sesiones_estudio (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                archivo TEXT,
                materia TEXT,
                fecha DATE,
                duracion_minutos INTEGER,
                segmentos_estudiados INTEGER,
                objetivo TEXT,
                completado BOOLEAN,
                notas TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS progreso_archivos (
                archivo TEXT PRIMARY KEY,
                materia TEXT,
                veces_estudiado INTEGER,
                tiempo_total_minutos INTEGER,
                ultima_posicion REAL,
                marcadores_json TEXT,
                notas_json TEXT,
                nivel_dominio INTEGER
            )
        ''')

        self.conn.commit()

    def crear_interfaz(self):
        # Crear notebook principal
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)

        # Pestañas
        self.tab_reproductor = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_reproductor, text="🎧 Reproductor")

        self.tab_biblioteca = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_biblioteca, text="📚 Biblioteca")

        self.tab_notas = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_notas, text="📝 Notas")

        self.tab_sesiones = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_sesiones, text="⏱️ Sesiones")

        self.tab_progreso = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_progreso, text="📊 Progreso")

        self.crear_tab_reproductor()
        self.crear_tab_biblioteca()
        self.crear_tab_notas()
        self.crear_tab_sesiones()
        self.crear_tab_progreso()

    def crear_tab_reproductor(self):
        # Panel principal dividido
        paned_main = ttk.PanedWindow(self.tab_reproductor, orient='horizontal')
        paned_main.pack(fill="both", expand=True)

        # Panel izquierdo - Controles
        left_panel = ttk.Frame(paned_main)
        paned_main.add(left_panel, weight=1)

        # Panel derecho - Visualización y notas
        right_panel = ttk.Frame(paned_main)
        paned_main.add(right_panel, weight=2)

        self.crear_controles_reproductor(left_panel)
        self.crear_panel_visualizacion(right_panel)

    def crear_controles_reproductor(self, parent):
        # Selección de archivo con información
        file_frame = ttk.LabelFrame(parent, text="📁 Archivo de Estudio", padding="10")
        file_frame.pack(fill="x", padx=5, pady=5)

        self.label_archivo = ttk.Label(file_frame, text="Selecciona un archivo para estudiar", foreground="gray")
        self.label_archivo.pack(anchor="w")

        btn_file_frame = ttk.Frame(file_frame)
        btn_file_frame.pack(fill="x", pady=5)

        ttk.Button(btn_file_frame, text="📂 Seleccionar", command=self.seleccionar_archivo).pack(side="left", padx=2)
        ttk.Button(btn_file_frame, text="📚 Desde Biblioteca", command=self.abrir_desde_biblioteca).pack(side="left", padx=2)
        ttk.Button(btn_file_frame, text="💾 Guardar en Biblioteca", command=self.guardar_en_biblioteca).pack(side="left", padx=2)

        # Materia y dificultad
        meta_frame = ttk.Frame(file_frame)
        meta_frame.pack(fill="x", pady=5)

        ttk.Label(meta_frame, text="Materia:").pack(side="left")
        ttk.Combobox(meta_frame, textvariable=self.materia_actual, values=self.materias, width=12).pack(side="left", padx=5)

        ttk.Label(meta_frame, text="Dificultad:").pack(side="left", padx=(10,0))
        ttk.Combobox(meta_frame, textvariable=self.dificultad_contenido,
                    values=["Fácil", "Media", "Difícil", "Muy Difícil"], width=10).pack(side="left", padx=5)

        # Controles de reproducción
        control_frame = ttk.LabelFrame(parent, text="🎮 Controles de Reproducción", padding="10")
        control_frame.pack(fill="x", padx=5, pady=5)

        # Botones principales
        btn_main_frame = ttk.Frame(control_frame)
        btn_main_frame.pack(pady=5)

        self.btn_reproducir = ttk.Button(btn_main_frame, text="▶️ Reproducir", command=self.reproducir, state="disabled", width=12)
        self.btn_reproducir.grid(row=0, column=0, padx=2)

        self.btn_pausar = ttk.Button(btn_main_frame, text="⏸️ Pausar", command=self.pausar, state="disabled", width=12)
        self.btn_pausar.grid(row=0, column=1, padx=2)

        self.btn_detener = ttk.Button(btn_main_frame, text="⏹️ Detener", command=self.detener, state="disabled", width=12)
        self.btn_detener.grid(row=0, column=2, padx=2)

        # Navegación
        nav_frame = ttk.Frame(control_frame)
        nav_frame.pack(pady=5)

        self.btn_anterior = ttk.Button(nav_frame, text="⏮️ Anterior", command=self.segmento_anterior, state="disabled", width=12)
        self.btn_anterior.grid(row=0, column=0, padx=2)

        self.btn_siguiente = ttk.Button(nav_frame, text="⏭️ Siguiente", command=self.segmento_siguiente, state="disabled", width=12)
        self.btn_siguiente.grid(row=0, column=1, padx=2)

        # Control de velocidad (más opciones para estudio)
        speed_frame = ttk.LabelFrame(parent, text="🏃 Velocidad de Estudio", padding="10")
        speed_frame.pack(fill="x", padx=5, pady=5)

        ttk.Label(speed_frame, text="Velocidad actual:").pack()
        self.label_velocidad = ttk.Label(speed_frame, text="1.00x", font=("Arial", 12, "bold"))
        self.label_velocidad.pack()

        ttk.Scale(speed_frame, from_=0.1, to=3.0, variable=self.velocidad, orient="horizontal",
                 command=self.cambiar_velocidad).pack(fill="x", pady=5)

        # Botones de velocidad predefinida para estudio
        speed_buttons = ttk.Frame(speed_frame)
        speed_buttons.pack()

        velocidades_estudio = [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0]
        for i, vel in enumerate(velocidades_estudio):
            ttk.Button(speed_buttons, text=f"{vel}x", width=6,
                      command=lambda v=vel: self.velocidad.set(v)).grid(row=i//4, column=i%4, padx=1, pady=1)

        # Configuración de repeticiones flexible
        repeat_frame = ttk.LabelFrame(parent, text="🔄 Configuración de Repetición", padding="10")
        repeat_frame.pack(fill="x", padx=5, pady=5)

        # Intervalo personalizable
        interval_frame = ttk.Frame(repeat_frame)
        interval_frame.pack(fill="x")

        ttk.Label(interval_frame, text="Repetir cada:").grid(row=0, column=0, sticky="w")
        interval_spin = tk.Spinbox(interval_frame, from_=5, to=600, textvariable=self.intervalo_segundos, width=8)
        interval_spin.grid(row=0, column=1, padx=5)
        ttk.Label(interval_frame, text="segundos").grid(row=0, column=2)

        # Botones de tiempo común para estudio
        time_presets = ttk.Frame(repeat_frame)
        time_presets.pack(pady=5)

        tiempos_comunes = [10, 15, 30, 60, 120, 300]  # 5 minutos máximo
        for tiempo in tiempos_comunes:
            ttk.Button(time_presets, text=f"{tiempo}s", width=8,
                      command=lambda t=tiempo: self.intervalo_segundos.set(t)).pack(side="left", padx=1)

        # Repeticiones
        rep_frame = ttk.Frame(repeat_frame)
        rep_frame.pack(fill="x", pady=5)

        ttk.Label(rep_frame, text="Repeticiones:").grid(row=0, column=0, sticky="w")
        rep_spin = tk.Spinbox(rep_frame, from_=1, to=20, textvariable=self.repeticiones, width=8)
        rep_spin.grid(row=0, column=1, padx=5)
        ttk.Label(rep_frame, text="veces").grid(row=0, column=2)

        # Marcadores categorizados
        bookmark_frame = ttk.LabelFrame(parent, text="🏷️ Marcadores por Categoría", padding="10")
        bookmark_frame.pack(fill="x", padx=5, pady=5)

        # Selector de categoría
        cat_frame = ttk.Frame(bookmark_frame)
        cat_frame.pack(fill="x")

        ttk.Label(cat_frame, text="Categoría:").pack(side="left")
        self.combo_categoria = ttk.Combobox(cat_frame, values=self.categorias_marcadores, width=12)
        self.combo_categoria.pack(side="left", padx=5)
        self.combo_categoria.set("Importante")

        ttk.Button(cat_frame, text="➕ Marcar", command=self.agregar_marcador_categorizado).pack(side="left", padx=5)

        # Lista de marcadores
        self.tree_marcadores = ttk.Treeview(bookmark_frame, height=6, columns=("categoria", "tiempo"), show="tree headings")
        self.tree_marcadores.heading("#0", text="Descripción")
        self.tree_marcadores.heading("categoria", text="Categoría")
        self.tree_marcadores.heading("tiempo", text="Tiempo")
        self.tree_marcadores.column("#0", width=150)
        self.tree_marcadores.column("categoria", width=80)
        self.tree_marcadores.column("tiempo", width=60)
        self.tree_marcadores.pack(fill="x", pady=5)
        self.tree_marcadores.bind('<Double-1>', self.ir_a_marcador_categorizado)

        # Botones de marcadores
        mark_buttons = ttk.Frame(bookmark_frame)
        mark_buttons.pack()

        ttk.Button(mark_buttons, text="🗑️ Eliminar", command=self.eliminar_marcador_categorizado).pack(side="left", padx=2)
        ttk.Button(mark_buttons, text="✏️ Editar", command=self.editar_marcador).pack(side="left", padx=2)

        # Estado y progreso
        status_frame = ttk.LabelFrame(parent, text="📊 Estado del Estudio", padding="10")
        status_frame.pack(fill="both", expand=True, padx=5, pady=5)

        self.label_estado = ttk.Label(status_frame, text="Listo para estudiar", font=("Arial", 10, "bold"))
        self.label_estado.pack(anchor="w")

        self.label_tiempo = ttk.Label(status_frame, text="")
        self.label_tiempo.pack(anchor="w")

        # Progreso visual
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=5)

        # Información de sesión actual
        self.label_sesion = ttk.Label(status_frame, text="", foreground="blue")
        self.label_sesion.pack(anchor="w")

    def crear_panel_visualizacion(self, parent):
        # Panel superior - Visualizador de onda
        viz_frame = ttk.LabelFrame(parent, text="📈 Visualización del Audio", padding="5")
        viz_frame.pack(fill="both", expand=True)

        # Crear figura de matplotlib
        self.fig = Figure(figsize=(12, 4), facecolor='white')
        self.ax = self.fig.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.fig, viz_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Configurar eventos
        self.canvas.mpl_connect('button_press_event', self.on_waveform_click)

        # Panel inferior - Notas rápidas
        notes_frame = ttk.LabelFrame(parent, text="📝 Notas Rápidas", padding="5")
        notes_frame.pack(fill="x", pady=5)

        # Entrada de notas
        note_entry_frame = ttk.Frame(notes_frame)
        note_entry_frame.pack(fill="x")

        ttk.Label(note_entry_frame, text="Nota:").pack(side="left")
        self.entry_nota_rapida = tk.Entry(note_entry_frame, width=50)
        self.entry_nota_rapida.pack(side="left", fill="x", expand=True, padx=5)
        ttk.Button(note_entry_frame, text="💾 Guardar", command=self.guardar_nota_rapida).pack(side="right")

        self.entry_nota_rapida.bind('<Return>', lambda e: self.guardar_nota_rapida())

        # Lista de notas para el archivo actual
        self.listbox_notas = tk.Listbox(notes_frame, height=4)
        self.listbox_notas.pack(fill="x", pady=5)

        # Inicializar visualización
        self.inicializar_visualizacion()

    def crear_tab_biblioteca(self):
        # Panel para organizar archivos por materia
        org_frame = ttk.LabelFrame(self.tab_biblioteca, text="📚 Organización por Materias", padding="10")
        org_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Selector de materia
        materia_frame = ttk.Frame(org_frame)
        materia_frame.pack(fill="x", pady=5)

        ttk.Label(materia_frame, text="Filtrar por materia:").pack(side="left")
        self.combo_filtro_materia = ttk.Combobox(materia_frame, values=["Todas"] + self.materias, width=15)
        self.combo_filtro_materia.pack(side="left", padx=5)
        self.combo_filtro_materia.set("Todas")
        self.combo_filtro_materia.bind('<<ComboboxSelected>>', self.filtrar_biblioteca)

        ttk.Button(materia_frame, text="🔄 Actualizar", command=self.actualizar_biblioteca).pack(side="right")

        # Tabla de archivos en biblioteca
        columns = ("archivo", "materia", "duracion", "estudiado", "progreso")
        self.tree_biblioteca = ttk.Treeview(org_frame, columns=columns, show="tree headings", height=15)

        self.tree_biblioteca.heading("#0", text="Nombre")
        self.tree_biblioteca.heading("materia", text="Materia")
        self.tree_biblioteca.heading("duracion", text="Duración")
        self.tree_biblioteca.heading("estudiado", text="Veces Estudiado")
        self.tree_biblioteca.heading("progreso", text="Progreso %")

        self.tree_biblioteca.column("#0", width=200)
        self.tree_biblioteca.column("materia", width=100)
        self.tree_biblioteca.column("duracion", width=80)
        self.tree_biblioteca.column("estudiado", width=100)
        self.tree_biblioteca.column("progreso", width=80)

        self.tree_biblioteca.pack(fill="both", expand=True, pady=5)
        self.tree_biblioteca.bind('<Double-1>', self.abrir_archivo_biblioteca)

        # Botones de biblioteca
        lib_buttons = ttk.Frame(org_frame)
        lib_buttons.pack(fill="x", pady=5)

        ttk.Button(lib_buttons, text="📂 Agregar Archivo", command=self.agregar_a_biblioteca).pack(side="left", padx=5)
        ttk.Button(lib_buttons, text="🗑️ Eliminar", command=self.eliminar_de_biblioteca).pack(side="left", padx=5)
        ttk.Button(lib_buttons, text="📊 Ver Detalles", command=self.ver_detalles_archivo).pack(side="left", padx=5)
        ttk.Button(lib_buttons, text="📁 Abrir Carpeta", command=self.abrir_carpeta_archivo).pack(side="right", padx=5)

    def crear_tab_notas(self):
        # Editor de notas avanzado
        editor_frame = ttk.LabelFrame(self.tab_notas, text="📝 Editor de Notas del Archivo Actual", padding="10")
        editor_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Herramientas del editor
        tools_frame = ttk.Frame(editor_frame)
        tools_frame.pack(fill="x", pady=5)

        ttk.Button(tools_frame, text="💾 Guardar", command=self.guardar_notas).pack(side="left", padx=2)
        ttk.Button(tools_frame, text="📤 Exportar", command=self.exportar_notas).pack(side="left", padx=2)
        ttk.Button(tools_frame, text="🔍 Buscar", command=self.buscar_en_notas).pack(side="left", padx=2)
        ttk.Button(tools_frame, text="🕐 Timestamp", command=self.insertar_timestamp).pack(side="left", padx=2)

        # Área de texto con scroll
        text_frame = ttk.Frame(editor_frame)
        text_frame.pack(fill="both", expand=True)

        self.text_notas = tk.Text(text_frame, wrap="word", font=("Arial", 11))
        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=self.text_notas.yview)
        self.text_notas.configure(yscrollcommand=scrollbar.set)

        self.text_notas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Panel de notas rápidas históricas
        history_frame = ttk.LabelFrame(self.tab_notas, text="📋 Historial de Notas", padding="10")
        history_frame.pack(fill="x", padx=10, pady=5)

        self.listbox_historial_notas = tk.Listbox(history_frame, height=6)
        self.listbox_historial_notas.pack(fill="x")

    def crear_tab_sesiones(self):
        # Configuración de sesión de estudio
        session_config_frame = ttk.LabelFrame(self.tab_sesiones, text="⏱️ Configurar Sesión de Estudio", padding="10")
        session_config_frame.pack(fill="x", padx=10, pady=5)

        # Objetivo de la sesión
        obj_frame = ttk.Frame(session_config_frame)
        obj_frame.pack(fill="x", pady=5)

        ttk.Label(obj_frame, text="Objetivo de la sesión:").pack(anchor="w")
        self.entry_objetivo = tk.Entry(obj_frame, width=60)
        self.entry_objetivo.pack(fill="x", pady=2)

        # Tiempo objetivo
        time_frame = ttk.Frame(session_config_frame)
        time_frame.pack(fill="x", pady=5)

        ttk.Label(time_frame, text="Tiempo objetivo:").pack(side="left")
        tk.Spinbox(time_frame, from_=5, to=240, textvariable=self.tiempo_objetivo, width=8).pack(side="left", padx=5)
        ttk.Label(time_frame, text="minutos").pack(side="left")

        # Configuración Pomodoro
        pomodoro_frame = ttk.Frame(session_config_frame)
        pomodoro_frame.pack(fill="x", pady=5)

        ttk.Label(pomodoro_frame, text="Estudio:").pack(side="left")
        tk.Spinbox(pomodoro_frame, from_=15, to=60, textvariable=self.temporizador_estudio, width=8).pack(side="left", padx=2)
        ttk.Label(pomodoro_frame, text="min").pack(side="left")

        ttk.Label(pomodoro_frame, text="Descanso:").pack(side="left", padx=(20,0))
        tk.Spinbox(pomodoro_frame, from_=5, to=30, textvariable=self.temporizador_descanso, width=8).pack(side="left", padx=2)
        ttk.Label(pomodoro_frame, text="min").pack(side="left")

        ttk.Checkbutton(pomodoro_frame, text="Auto-pausa", variable=self.auto_pausa).pack(side="right")

        # Controles de sesión
        session_controls = ttk.Frame(session_config_frame)
        session_controls.pack(fill="x", pady=10)

        self.btn_iniciar_sesion = ttk.Button(session_controls, text="▶️ Iniciar Sesión", command=self.iniciar_sesion)
        self.btn_iniciar_sesion.pack(side="left", padx=5)

        self.btn_pausar_sesion = ttk.Button(session_controls, text="⏸️ Pausar Sesión", command=self.pausar_sesion, state="disabled")
        self.btn_pausar_sesion.pack(side="left", padx=5)

        self.btn_finalizar_sesion = ttk.Button(session_controls, text="⏹️ Finalizar Sesión", command=self.finalizar_sesion, state="disabled")
        self.btn_finalizar_sesion.pack(side="left", padx=5)

        # Estado actual de la sesión
        status_session_frame = ttk.LabelFrame(self.tab_sesiones, text="📊 Estado Actual", padding="10")
        status_session_frame.pack(fill="x", padx=10, pady=5)

        self.label_sesion_tiempo = ttk.Label(status_session_frame, text="Sin sesión activa", font=("Arial", 14, "bold"))
        self.label_sesion_tiempo.pack()

        self.label_objetivo_actual = ttk.Label(status_session_frame, text="")
        self.label_objetivo_actual.pack()

        # Barra de progreso de sesión
        self.progress_sesion = ttk.Progressbar(status_session_frame, maximum=100)
        self.progress_sesion.pack(fill="x", pady=5)

        # Historial de sesiones
        history_session_frame = ttk.LabelFrame(self.tab_sesiones, text="📚 Historial de Sesiones", padding="10")
        history_session_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Tabla de sesiones
        session_columns = ("fecha", "archivo", "materia", "duracion", "objetivo", "completado")
        self.tree_sesiones = ttk.Treeview(history_session_frame, columns=session_columns, show="tree headings")

        self.tree_sesiones.heading("#0", text="ID")
        self.tree_sesiones.heading("fecha", text="Fecha")
        self.tree_sesiones.heading("archivo", text="Archivo")
        self.tree_sesiones.heading("materia", text="Materia")
        self.tree_sesiones.heading("duracion", text="Duración")
        self.tree_sesiones.heading("objetivo", text="Objetivo")
        self.tree_sesiones.heading("completado", text="Completado")

        self.tree_sesiones.column("#0", width=50)
        self.tree_sesiones.column("fecha", width=100)
        self.tree_sesiones.column("archivo", width=150)
        self.tree_sesiones.column("materia", width=100)
        self.tree_sesiones.column("duracion", width=80)
        self.tree_sesiones.column("objetivo", width=200)
        self.tree_sesiones.column("completado", width=80)

        self.tree_sesiones.pack(fill="both", expand=True)

    def crear_tab_progreso(self):
        # Estadísticas generales
        stats_frame = ttk.LabelFrame(self.tab_progreso, text="📊 Estadísticas Generales", padding="10")
        stats_frame.pack(fill="x", padx=10, pady=5)

        self.labels_stats_generales = {}
        stats_items = [
            ("🕐 Tiempo total de estudio:", "tiempo_total"),
            ("📚 Archivos estudiados:", "archivos_estudiados"),
            ("📝 Sesiones completadas:", "sesiones_completadas"),
            ("🎯 Objetivos cumplidos:", "objetivos_cumplidos")
        ]

        stats_grid = ttk.Frame(stats_frame)
        stats_grid.pack()

        for i, (texto, key) in enumerate(stats_items):
            row = i // 2
            col = (i % 2) * 2

            ttk.Label(stats_grid, text=texto).grid(row=row, column=col, sticky="w", padx=5, pady=2)
            self.labels_stats_generales[key] = ttk.Label(stats_grid, text="0", font=("Arial", 10, "bold"))
            self.labels_stats_generales[key].grid(row=row, column=col+1, sticky="w", padx=10, pady=2)

        # Progreso por materia
        materia_progress_frame = ttk.LabelFrame(self.tab_progreso, text="📚 Progreso por Materia", padding="10")
        materia_progress_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Gráfico de progreso
        self.fig_progreso = Figure(figsize=(10, 6), facecolor='white')
        self.ax_progreso = self.fig_progreso.add_subplot(111)

        self.canvas_progreso = FigureCanvasTkAgg(self.fig_progreso, materia_progress_frame)
        self.canvas_progreso.get_tk_widget().pack(fill="both", expand=True)

        # Controles del gráfico
        graph_controls = ttk.Frame(materia_progress_frame)
        graph_controls.pack(fill="x", pady=5)

        ttk.Button(graph_controls, text="🔄 Actualizar Gráfico", command=self.actualizar_grafico_progreso).pack(side="left", padx=5)
        ttk.Button(graph_controls, text="📤 Exportar Datos", command=self.exportar_progreso).pack(side="right", padx=5)

    def seleccionar_archivo(self):
        filetypes = [
            ("Archivos de Audio", "*.mp3 *.wav *.ogg *.m4a *.flac *.aac"),
            ("MP3", "*.mp3"),
            ("WAV", "*.wav"),
            ("Todos los archivos", "*.*")
        ]

        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo para estudiar",
            filetypes=filetypes
        )

        if archivo:
            self.cargar_archivo_estudio(archivo)

    def cargar_archivo_estudio(self, archivo):
        try:
            self.archivo_audio = archivo
            nombre_archivo = os.path.basename(archivo)
            self.label_archivo.config(text=nombre_archivo, foreground="black")

            # Cargar audio
            self.audio_segment = AudioSegment.from_file(archivo)
            self.duracion_total = len(self.audio_segment) / 1000

            # Actualizar información
            minutos = int(self.duracion_total // 60)
            segundos = int(self.duracion_total % 60)
            self.label_tiempo.config(text=f"Duración: {minutos}:{segundos:02d}")

            # Habilitar controles
            self.btn_reproducir.config(state="normal")
            self.btn_anterior.config(state="normal")
            self.btn_siguiente.config(state="normal")

            # Cargar datos previos del archivo
            self.cargar_datos_archivo()

            # Actualizar visualización
            self.cargar_waveform()

            self.label_estado.config(text="Archivo cargado - Listo para estudiar")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el archivo: {str(e)}")

    def cargar_datos_archivo(self):
        if not self.archivo_audio:
            return

        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM progreso_archivos WHERE archivo = ?', (self.archivo_audio,))
        resultado = cursor.fetchone()

        if resultado:
            # Cargar marcadores
            if resultado[5]:  # marcadores_json
                try:
                    self.marcadores_categorizados = json.loads(resultado[5])
                    self.actualizar_tree_marcadores()
                except:
                    self.marcadores_categorizados = {}

            # Cargar notas
            if resultado[6]:  # notas_json
                try:
                    self.notas_archivo = json.loads(resultado[6])
                    self.actualizar_notas_display()
                except:
                    self.notas_archivo = {}

            # Establecer materia
            if resultado[1]:  # materia
                self.materia_actual.set(resultado[1])

            # Posición anterior
            if resultado[4]:  # ultima_posicion
                self.posicion_actual = resultado[4] * 1000

    def cargar_waveform(self):
        if not self.audio_segment:
            return

        try:
            # Obtener samples para visualización
            samples = self.audio_segment.get_array_of_samples()
            if self.audio_segment.channels == 2:
                samples = np.array(samples).reshape((-1, 2))
                samples = samples.mean(axis=1)
            else:
                samples = np.array(samples)

            # Reducir resolución para performance
            if len(samples) > 50000:
                step = len(samples) // 50000
                samples = samples[::step]

            tiempo = np.linspace(0, self.duracion_total, len(samples))

            # Dibujar
            self.ax.clear()
            self.ax.plot(tiempo, samples, color='#2E8B57', linewidth=0.7, alpha=0.8)
            self.ax.set_title(f"📊 {os.path.basename(self.archivo_audio)}", fontsize=12, pad=10)
            self.ax.set_xlabel("Tiempo (segundos)", fontsize=10)
            self.ax.set_ylabel("Amplitud", fontsize=10)
            self.ax.grid(True, alpha=0.3)

            # Marcar segmentos y marcadores
            self.marcar_elementos_visuales()

            self.canvas.draw()

        except Exception as e:
            print(f"Error al cargar waveform: {e}")

    def marcar_elementos_visuales(self):
        if not self.audio_segment:
            return

        # Marcar segmentos de estudio
        intervalo = self.intervalo_segundos.get()
        for i in range(0, int(self.duracion_total), intervalo):
            self.ax.axvline(x=i, color='orange', alpha=0.4, linestyle='--', linewidth=1)

        # Marcar posición actual
        if self.posicion_actual > 0:
            tiempo_actual = self.posicion_actual / 1000
            self.ax.axvline(x=tiempo_actual, color='red', alpha=0.8, linewidth=2, label='Posición actual')

        # Marcar marcadores categorizados
        colores_categoria = {
            "Importante": "red",
            "Revisar": "orange",
            "Difícil": "purple",
            "Completado": "green",
            "Pregunta": "blue"
        }

        for categoria, marcadores in self.marcadores_categorizados.items():
            color = colores_categoria.get(categoria, "gray")
            for marcador in marcadores:
                self.ax.axvline(x=marcador['tiempo'], color=color, alpha=0.7, linewidth=1.5)

    def on_waveform_click(self, event):
        if event.inaxes != self.ax or not self.audio_segment:
            return

        tiempo_click = event.xdata
        if tiempo_click is None:
            return

        self.saltar_a_posicion(tiempo_click)

    def reproducir(self):
        if not self.archivo_audio:
            messagebox.showwarning("Advertencia", "Selecciona un archivo para estudiar")
            return

        if self.pausado:
            pygame.mixer.music.unpause()
            self.pausado = False
            self.label_estado.config(text="Estudiando (reanudado)")
        else:
            self.reproduciendo = True
            self.hilo_reproduccion = threading.Thread(target=self.reproducir_para_estudio)
            self.hilo_reproduccion.daemon = True
            self.hilo_reproduccion.start()

        self.btn_reproducir.config(state="disabled")
        self.btn_pausar.config(state="normal")
        self.btn_detener.config(state="normal")

    def reproducir_para_estudio(self):
        try:
            intervalo_ms = self.intervalo_segundos.get() * 1000
            repeticiones = self.repeticiones.get()
            velocidad = self.velocidad.get()

            while self.reproduciendo and self.posicion_actual < len(self.audio_segment):
                inicio = int(self.posicion_actual)
                fin = min(inicio + intervalo_ms, len(self.audio_segment))

                segmento = self.audio_segment[inicio:fin]

                # Aplicar velocidad si es diferente de 1.0
                if velocidad != 1.0:
                    nuevo_frame_rate = int(segmento.frame_rate * velocidad)
                    segmento = segmento._spawn(segmento.raw_data, overrides={"frame_rate": nuevo_frame_rate})

                # Actualizar estado
                tiempo_actual = inicio / 1000
                self.actualizar_estado_estudio(tiempo_actual, repeticiones)

                # Reproducir las repeticiones
                for rep in range(repeticiones):
                    if not self.reproduciendo:
                        break

                    self.reproducir_segmento(segmento)

                    # Esperar que termine
                    duracion_segmento = len(segmento) / 1000 / velocidad
                    tiempo_espera = 0
                    while tiempo_espera < duracion_segmento and self.reproduciendo:
                        if self.pausado:
                            while self.pausado and self.reproduciendo:
                                time.sleep(0.1)
                        time.sleep(0.1)
                        tiempo_espera += 0.1

                        # Actualizar progreso
                        progreso = ((inicio + (rep * len(segmento))) / len(self.audio_segment)) * 100
                        self.root.after(0, lambda p=progreso: self.progress_var.set(p))

                # Avanzar al siguiente segmento
                self.posicion_actual = fin

                # Auto-pausa si está configurado
                if self.auto_pausa.get() and rep == repeticiones - 1:
                    self.root.after(0, self.pausar)
                    break

            # Completado
            if self.reproduciendo:
                self.root.after(0, lambda: self.label_estado.config(text="Estudio completado"))
                self.root.after(0, self.detener)

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Error durante el estudio: {str(e)}"))
            self.root.after(0, self.detener)

    def reproducir_segmento(self, segmento):
        temp_file = "temp_study_segment.wav"
        segmento.export(temp_file, format="wav")

        pygame.mixer.music.load(temp_file)
        pygame.mixer.music.set_volume(self.volumen.get())
        pygame.mixer.music.play()

        # Limpiar archivo temporal después
        threading.Timer(len(segmento) / 1000 + 1, lambda: self.limpiar_temp_file(temp_file)).start()

    def limpiar_temp_file(self, filename):
        try:
            if os.path.exists(filename):
                os.remove(filename)
        except:
            pass

    def pausar(self):
        if self.reproduciendo:
            pygame.mixer.music.pause()
            self.pausado = True
            self.label_estado.config(text="Pausado - Presiona para continuar")
            self.btn_reproducir.config(state="normal")
            self.btn_pausar.config(state="disabled")

    def detener(self):
        self.reproduciendo = False
        self.pausado = False
        pygame.mixer.music.stop()

        # Guardar progreso
        self.guardar_progreso_archivo()

        self.label_estado.config(text="Detenido - Listo para continuar")
        self.btn_reproducir.config(state="normal")
        self.btn_pausar.config(state="disabled")
        self.btn_detener.config(state="disabled")

    def cambiar_velocidad(self, valor):
        velocidad = float(valor)
        self.label_velocidad.config(text=f"{velocidad:.2f}x")

    def segmento_anterior(self):
        if not self.audio_segment:
            return

        intervalo = self.intervalo_segundos.get() * 1000
        nueva_posicion = max(0, self.posicion_actual - intervalo)
        self.saltar_a_posicion(nueva_posicion / 1000)

    def segmento_siguiente(self):
        if not self.audio_segment:
            return

        intervalo = self.intervalo_segundos.get() * 1000
        nueva_posicion = min(len(self.audio_segment), self.posicion_actual + intervalo)
        self.saltar_a_posicion(nueva_posicion / 1000)

    def saltar_a_posicion(self, tiempo_segundos):
        self.posicion_actual = tiempo_segundos * 1000
        self.cargar_waveform()  # Actualizar visualización

        if self.reproduciendo:
            self.detener()
            time.sleep(0.1)
            self.reproducir()

    def agregar_marcador_categorizado(self):
        if not self.audio_segment:
            return

        categoria = self.combo_categoria.get()
        if not categoria:
            categoria = "Importante"

        tiempo = self.posicion_actual / 1000

        # Diálogo para descripción
        descripcion = simpledialog.askstring("Nuevo Marcador",
                                            f"Descripción del marcador ({categoria}):",
                                            initialvalue=f"Punto importante en {int(tiempo//60)}:{int(tiempo%60):02d}")

        if descripcion:
            if categoria not in self.marcadores_categorizados:
                self.marcadores_categorizados[categoria] = []

            marcador = {
                'tiempo': tiempo,
                'descripcion': descripcion,
                'timestamp': datetime.now().isoformat()
            }

            self.marcadores_categorizados[categoria].append(marcador)
            self.actualizar_tree_marcadores()
            self.cargar_waveform()
            self.guardar_progreso_archivo()

    def actualizar_tree_marcadores(self):
        # Limpiar tree
        for item in self.tree_marcadores.get_children():
            self.tree_marcadores.delete(item)

        # Agregar marcadores
        for categoria, marcadores in self.marcadores_categorizados.items():
            for marcador in marcadores:
                tiempo = marcador['tiempo']
                minutos = int(tiempo // 60)
                segundos = int(tiempo % 60)
                tiempo_str = f"{minutos}:{segundos:02d}"

                self.tree_marcadores.insert("", "end",
                                          text=marcador['descripcion'],
                                          values=(categoria, tiempo_str))

    def ir_a_marcador_categorizado(self, event):
        seleccion = self.tree_marcadores.selection()
        if seleccion:
            item = self.tree_marcadores.item(seleccion[0])
            tiempo_str = item['values'][1]  # tiempo
            categoria = item['values'][0]   # categoria
            descripcion = item['text']

            # Encontrar el marcador exacto
            for marcador in self.marcadores_categorizados.get(categoria, []):
                if marcador['descripcion'] == descripcion:
                    self.saltar_a_posicion(marcador['tiempo'])
                    break

    def eliminar_marcador_categorizado(self):
        seleccion = self.tree_marcadores.selection()
        if seleccion:
            item = self.tree_marcadores.item(seleccion[0])
            categoria = item['values'][0]
            descripcion = item['text']

            # Eliminar marcador
            if categoria in self.marcadores_categorizados:
                self.marcadores_categorizados[categoria] = [
                    m for m in self.marcadores_categorizados[categoria]
                    if m['descripcion'] != descripcion
                ]

                if not self.marcadores_categorizados[categoria]:
                    del self.marcadores_categorizados[categoria]

            self.actualizar_tree_marcadores()
            self.cargar_waveform()
            self.guardar_progreso_archivo()

    def editar_marcador(self):
        seleccion = self.tree_marcadores.selection()
        if seleccion:
            item = self.tree_marcadores.item(seleccion[0])
            categoria = item['values'][0]
            descripcion_actual = item['text']

            nueva_descripcion = simpledialog.askstring("Editar Marcador",
                                                      "Nueva descripción:",
                                                      initialvalue=descripcion_actual)

            if nueva_descripcion:
                # Actualizar descripción
                for marcador in self.marcadores_categorizados.get(categoria, []):
                    if marcador['descripcion'] == descripcion_actual:
                        marcador['descripcion'] = nueva_descripcion
                        break

                self.actualizar_tree_marcadores()
                self.guardar_progreso_archivo()

    def guardar_nota_rapida(self):
        nota = self.entry_nota_rapida.get().strip()
        if nota and self.archivo_audio:
            tiempo = self.posicion_actual / 1000
            timestamp = datetime.now().strftime("%H:%M:%S")

            nota_completa = f"[{timestamp}] {nota}"

            archivo_key = os.path.basename(self.archivo_audio)
            if archivo_key not in self.notas_archivo:
                self.notas_archivo[archivo_key] = []

            self.notas_archivo[archivo_key].append({
                'tiempo': tiempo,
                'nota': nota,
                'timestamp': timestamp
            })

            self.listbox_notas.insert(0, nota_completa)
            self.entry_nota_rapida.delete(0, tk.END)
            self.guardar_progreso_archivo()

    def actualizar_estado_estudio(self, tiempo_actual, repeticiones):
        minutos = int(tiempo_actual // 60)
        segundos = int(tiempo_actual % 60)

        estado = f"📚 Estudiando {minutos}:{segundos:02d} | Reps: {repeticiones} | {self.materia_actual.get()}"
        self.root.after(0, lambda: self.label_estado.config(text=estado))

        # Actualizar progreso
        if self.duracion_total > 0:
            progreso = (tiempo_actual / self.duracion_total) * 100
            self.root.after(0, lambda: self.progress_var.set(progreso))

    def inicializar_visualizacion(self):
        self.ax.set_title("Selecciona un archivo para comenzar a estudiar", fontsize=12)
        self.ax.set_xlabel("Tiempo (segundos)")
        self.ax.set_ylabel("Amplitud")
        self.ax.grid(True, alpha=0.3)
        self.canvas.draw()

    def iniciar_sesion(self):
        objetivo = self.entry_objetivo.get().strip()
        if not objetivo:
            messagebox.showwarning("Advertencia", "Define un objetivo para la sesión")
            return

        if not self.archivo_audio:
            messagebox.showwarning("Advertencia", "Selecciona un archivo para estudiar")
            return

        self.sesion_actual = {
            'objetivo': objetivo,
            'archivo': self.archivo_audio,
            'materia': self.materia_actual.get(),
            'inicio': datetime.now(),
            'tiempo_objetivo': self.tiempo_objetivo.get()
        }

        self.tiempo_inicio_sesion = datetime.now()

        # Actualizar interfaz
        self.btn_iniciar_sesion.config(state="disabled")
        self.btn_pausar_sesion.config(state="normal")
        self.btn_finalizar_sesion.config(state="normal")

        self.label_objetivo_actual.config(text=f"Objetivo: {objetivo}")
        self.label_sesion.config(text=f"Sesión activa: {objetivo[:30]}...")

        # Iniciar temporizador
        self.actualizar_temporizador_sesion()

    def actualizar_temporizador_sesion(self):
        if self.sesion_actual:
            tiempo_transcurrido = datetime.now() - self.tiempo_inicio_sesion
            minutos_transcurridos = tiempo_transcurrido.total_seconds() / 60

            tiempo_objetivo = self.sesion_actual['tiempo_objetivo']
            progreso = min((minutos_transcurridos / tiempo_objetivo) * 100, 100)

            self.progress_sesion['value'] = progreso

            # Actualizar etiqueta de tiempo
            mins = int(minutos_transcurridos)
            secs = int((minutos_transcurridos - mins) * 60)
            tiempo_str = f"⏱️ {mins:02d}:{secs:02d} / {tiempo_objetivo} min"

            self.label_sesion_tiempo.config(text=tiempo_str)

            # Continuar actualizando si la sesión está activa
            if progreso < 100:
                self.root.after(1000, self.actualizar_temporizador_sesion)
            else:
                self.notificar_objetivo_completado()

    def notificar_objetivo_completado(self):
        messagebox.showinfo("🎉 ¡Objetivo Completado!",
                          f"Has completado tu objetivo de estudio de {self.sesion_actual['tiempo_objetivo']} minutos.\n\n"
                          f"Objetivo: {self.sesion_actual['objetivo']}")

    def pausar_sesion(self):
        # Implementar pausa de sesión
        pass

    def finalizar_sesion(self):
        if self.sesion_actual:
            # Calcular duración
            duracion = datetime.now() - self.tiempo_inicio_sesion
            duracion_minutos = int(duracion.total_seconds() / 60)

            # Guardar en base de datos
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO sesiones_estudio
                (archivo, materia, fecha, duracion_minutos, objetivo, completado, notas)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.sesion_actual['archivo'],
                self.sesion_actual['materia'],
                datetime.now().date(),
                duracion_minutos,
                self.sesion_actual['objetivo'],
                duracion_minutos >= self.sesion_actual['tiempo_objetivo'],
                ""
            ))
            self.conn.commit()

            # Reiniciar interfaz
            self.sesion_actual = None
            self.btn_iniciar_sesion.config(state="normal")
            self.btn_pausar_sesion.config(state="disabled")
            self.btn_finalizar_sesion.config(state="disabled")

            self.label_sesion_tiempo.config(text="Sin sesión activa")
            self.label_objetivo_actual.config(text="")
            self.label_sesion.config(text="")
            self.progress_sesion['value'] = 0

            # Actualizar historial
            self.actualizar_historial_sesiones()

            messagebox.showinfo("Sesión Finalizada",
                              f"Sesión completada: {duracion_minutos} minutos\n"
                              f"Objetivo: {self.sesion_actual['objetivo'] if self.sesion_actual else 'N/A'}")

    def actualizar_historial_sesiones(self):
        # Limpiar tree
        for item in self.tree_sesiones.get_children():
            self.tree_sesiones.delete(item)

        # Cargar sesiones de la base de datos
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM sesiones_estudio ORDER BY fecha DESC LIMIT 50')
        sesiones = cursor.fetchall()

        for sesion in sesiones:
            archivo = os.path.basename(sesion[1]) if sesion[1] else ""
            completado = "✅" if sesion[6] else "❌"

            self.tree_sesiones.insert("", "end",
                                    text=str(sesion[0]),
                                    values=(sesion[3], archivo, sesion[2], f"{sesion[4]}m", sesion[5], completado))

    def guardar_progreso_archivo(self):
        if not self.archivo_audio:
            return

        cursor = self.conn.cursor()

        # Preparar datos JSON
        marcadores_json = json.dumps(self.marcadores_categorizados)
        notas_json = json.dumps(self.notas_archivo)

        # Insertar o actualizar
        cursor.execute('''
            INSERT OR REPLACE INTO progreso_archivos
            (archivo, materia, veces_estudiado, tiempo_total_minutos, ultima_posicion, marcadores_json, notas_json, nivel_dominio)
            VALUES (?, ?, COALESCE((SELECT veces_estudiado FROM progreso_archivos WHERE archivo = ?) + 1, 1),
                    COALESCE((SELECT tiempo_total_minutos FROM progreso_archivos WHERE archivo = ?), 0),
                    ?, ?, ?, ?)
        ''', (
            self.archivo_audio,
            self.materia_actual.get(),
            self.archivo_audio,
            self.archivo_audio,
            self.posicion_actual / 1000,
            marcadores_json,
            notas_json,
            5  # nivel_dominio por defecto
        ))

        self.conn.commit()

    def guardar_en_biblioteca(self):
        if not self.archivo_audio:
            messagebox.showwarning("Advertencia", "No hay archivo cargado")
            return

        self.guardar_progreso_archivo()
        messagebox.showinfo("Éxito", "Archivo guardado en la biblioteca")
        self.actualizar_biblioteca()

    def actualizar_biblioteca(self):
        # Limpiar tree
        for item in self.tree_biblioteca.get_children():
            self.tree_biblioteca.delete(item)

        # Cargar archivos de la biblioteca
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM progreso_archivos')
        archivos = cursor.fetchall()

        for archivo_data in archivos:
            nombre = os.path.basename(archivo_data[0])
            materia = archivo_data[1]
            veces_estudiado = archivo_data[2]

            # Calcular duración si el archivo existe
            duracion = "N/A"
            if os.path.exists(archivo_data[0]):
                try:
                    audio = AudioSegment.from_file(archivo_data[0])
                    mins = len(audio) // (1000 * 60)
                    duracion = f"{mins}m"
                except:
                    duracion = "Error"

            # Calcular progreso (simplificado)
            progreso = min(archivo_data[2] * 10, 100)  # 10% por cada vez estudiado

            self.tree_biblioteca.insert("", "end",
                                      text=nombre,
                                      values=(materia, duracion, veces_estudiado, f"{progreso}%"))

    def abrir_archivo_biblioteca(self, event):
        seleccion = self.tree_biblioteca.selection()
        if seleccion:
            # Obtener el archivo seleccionado
            cursor = self.conn.cursor()
            cursor.execute('SELECT archivo FROM progreso_archivos')
            archivos = cursor.fetchall()

            if archivos:
                archivo_seleccionado = archivos[self.tree_biblioteca.index(seleccion[0])][0]
                if os.path.exists(archivo_seleccionado):
                    self.cargar_archivo_estudio(archivo_seleccionado)
                else:
                    messagebox.showerror("Error", "El archivo ya no existe en esa ubicación")

    def abrir_desde_biblioteca(self):
        # Mostrar diálogo de biblioteca
        self.notebook.select(self.tab_biblioteca)

    def configurar_atajos(self):
        # Atajos básicos
        self.root.bind('<space>', lambda e: self.reproducir() if not self.reproduciendo or self.pausado else self.pausar())
        self.root.bind('<Control-s>', lambda e: self.detener())
        self.root.bind('<Control-o>', lambda e: self.seleccionar_archivo())

        # Navegación
        self.root.bind('<Left>', lambda e: self.saltar_a_posicion(max(0, self.posicion_actual/1000 - 5)))
        self.root.bind('<Right>', lambda e: self.saltar_a_posicion(min(self.duracion_total, self.posicion_actual/1000 + 5)))
        self.root.bind('<Control-Left>', lambda e: self.segmento_anterior())
        self.root.bind('<Control-Right>', lambda e: self.segmento_siguiente())

        # Marcadores y notas
        self.root.bind('<Control-m>', lambda e: self.agregar_marcador_categorizado())
        self.root.bind('<Control-n>', lambda e: self.entry_nota_rapida.focus())

        # Velocidades
        self.root.bind('<plus>', lambda e: self.velocidad.set(min(3.0, self.velocidad.get() + 0.1)))
        self.root.bind('<minus>', lambda e: self.velocidad.set(max(0.1, self.velocidad.get() - 0.1)))

        # Sesiones
        self.root.bind('<F5>', lambda e: self.iniciar_sesion())
        self.root.bind('<F6>', lambda e: self.finalizar_sesion())

        self.root.focus_set()

    def cargar_configuracion(self):
        try:
            if os.path.exists('config_educativo.json'):
                with open('config_educativo.json', 'r') as f:
                    config = json.load(f)
                # Cargar configuraciones guardadas
        except Exception as e:
            print(f"Error al cargar configuración: {e}")

    def guardar_configuracion(self):
        try:
            config = {
                'ultima_materia': self.materia_actual.get(),
                'configuraciones': {
                    'velocidad': self.velocidad.get(),
                    'intervalo': self.intervalo_segundos.get(),
                    'repeticiones': self.repeticiones.get(),
                    'tiempo_objetivo': self.tiempo_objetivo.get()
                }
            }

            with open('config_educativo.json', 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error al guardar configuración: {e}")

    def on_closing(self):
        # Detener reproducción
        self.reproduciendo = False

        # Guardar progreso final
        if self.archivo_audio:
            self.guardar_progreso_archivo()

        # Finalizar sesión si está activa
        if self.sesion_actual:
            self.finalizar_sesion()

        # Guardar configuración
        self.guardar_configuracion()

        # Cerrar base de datos
        self.conn.close()

        # Limpiar archivos temporales
        if os.path.exists("temp_study_segment.wav"):
            try:
                os.remove("temp_study_segment.wav")
            except:
                pass

        self.root.destroy()

    # Métodos adicionales para completar funcionalidad...
    def actualizar_notas_display(self):
        # Actualizar display de notas
        pass

    def guardar_notas(self):
        # Guardar notas del editor
        pass

    def exportar_notas(self):
        # Exportar notas a archivo
        pass

    def buscar_en_notas(self):
        # Buscar en notas
        pass

    def insertar_timestamp(self):
        # Insertar timestamp actual
        if self.audio_segment:
            tiempo = self.posicion_actual / 1000
            timestamp = f"[{int(tiempo//60)}:{int(tiempo%60):02d}] "
            self.text_notas.insert(tk.INSERT, timestamp)

    def agregar_a_biblioteca(self):
        # Agregar archivo a biblioteca
        self.seleccionar_archivo()

    def eliminar_de_biblioteca(self):
        # Eliminar de biblioteca
        pass

    def ver_detalles_archivo(self):
        # Ver detalles del archivo
        pass

    def abrir_carpeta_archivo(self):
        # Abrir carpeta del archivo
        pass

    def filtrar_biblioteca(self, event):
        # Filtrar biblioteca por materia
        pass

    def actualizar_grafico_progreso(self):
        # Actualizar gráfico de progreso
        pass

    def exportar_progreso(self):
        # Exportar datos de progreso
        pass

    def ejecutar(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.actualizar_historial_sesiones()
        self.actualizar_biblioteca()
        self.root.mainloop()

if __name__ == "__main__":
    app = ReproductorEducativoGeneral()
    app.ejecutar()