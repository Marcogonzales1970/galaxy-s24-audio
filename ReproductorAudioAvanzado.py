import pygame
import time
import os
import json
import random
import threading
import wave
import pyaudio
from datetime import datetime, timedelta
from tkinter import filedialog, messagebox, colorchooser
import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from pydub import AudioSegment
from pydub.effects import normalize, high_pass_filter, low_pass_filter
import librosa

class ReproductorAudioAvanzado:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎵 Reproductor de Audio Profesional")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2b2b2b')

        # Variables de control de audio
        self.archivo_audio = None
        self.audio_segment = None
        self.audio_original = None
        self.duracion_total = 0
        self.posicion_actual = 0
        self.reproduciendo = False
        self.pausado = False
        self.grabando = False
        self.hilo_reproduccion = None
        self.hilo_grabacion = None

        # Variables de configuración
        self.velocidad = tk.DoubleVar(value=1.0)
        self.intervalo_segundos = tk.IntVar(value=60)
        self.repeticiones = tk.IntVar(value=2)
        self.volumen = tk.DoubleVar(value=0.7)
        self.modo_oscuro = tk.BooleanVar(value=True)
        self.modo_aleatorio = tk.BooleanVar(value=False)
        self.saltar_silencios = tk.BooleanVar(value=False)
        self.loop_activo = tk.BooleanVar(value=False)

        # Variables de loop personalizado
        self.loop_inicio = 0
        self.loop_fin = 0
        self.seleccionando_loop = False

        # Variables de ecualizador
        self.eq_graves = tk.DoubleVar(value=0)
        self.eq_medios = tk.DoubleVar(value=0)
        self.eq_agudos = tk.DoubleVar(value=0)

        # Sistema de marcadores
        self.marcadores = []

        # Estadísticas
        self.estadisticas = {
            'tiempo_total_reproduccion': 0,
            'segmentos_reproducidos': 0,
            'repeticiones_totales': 0,
            'sesiones_estudio': 0,
            'tiempo_inicio_sesion': None
        }

        # Perfiles de configuración
        self.perfiles = {}
        self.perfil_actual = "Default"

        # Sistema de subtítulos
        self.subtitulos = []
        self.subtitulo_actual = ""

        # Grabación
        self.grabacion_audio = None
        self.pyaudio_instance = pyaudio.PyAudio()

        # Inicializar pygame
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=1024)
        pygame.mixer.init()

        self.cargar_configuracion()
        self.crear_interfaz()
        self.aplicar_tema()
        self.configurar_atajos()

    def crear_interfaz(self):
        # Crear notebook para pestañas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Pestaña Principal
        self.tab_principal = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_principal, text="🎵 Reproductor")

        # Pestaña de Configuración
        self.tab_config = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_config, text="⚙️ Configuración")

        # Pestaña de Estadísticas
        self.tab_stats = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_stats, text="📊 Estadísticas")

        # Pestaña de Ecualizador
        self.tab_eq = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_eq, text="🎛️ Ecualizador")

        self.crear_tab_principal()
        self.crear_tab_configuracion()
        self.crear_tab_estadisticas()
        self.crear_tab_ecualizador()

    def crear_tab_principal(self):
        # Frame principal dividido
        paned = ttk.PanedWindow(self.tab_principal, orient='horizontal')
        paned.pack(fill="both", expand=True)

        # Panel izquierdo - Controles
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=1)

        # Panel derecho - Visualizador
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=2)

        self.crear_controles_principales(left_frame)
        self.crear_visualizador(right_frame)

    def crear_controles_principales(self, parent):
        # Selección de archivo
        file_frame = ttk.LabelFrame(parent, text="📁 Archivo", padding="10")
        file_frame.pack(fill="x", padx=5, pady=5)

        self.label_archivo = ttk.Label(file_frame, text="Ningún archivo seleccionado", foreground="gray")
        self.label_archivo.pack(anchor="w")

        btn_frame = ttk.Frame(file_frame)
        btn_frame.pack(fill="x", pady=5)

        ttk.Button(btn_frame, text="📂 Seleccionar", command=self.seleccionar_archivo).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="📋 Subtítulos", command=self.cargar_subtitulos).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="💾 Exportar Segmento", command=self.exportar_segmento_actual).pack(side="left", padx=2)

        # Controles de reproducción
        control_frame = ttk.LabelFrame(parent, text="🎮 Controles", padding="10")
        control_frame.pack(fill="x", padx=5, pady=5)

        btn_control_frame = ttk.Frame(control_frame)
        btn_control_frame.pack()

        self.btn_reproducir = ttk.Button(btn_control_frame, text="▶️", command=self.reproducir, state="disabled", width=4)
        self.btn_reproducir.grid(row=0, column=0, padx=2)

        self.btn_pausar = ttk.Button(btn_control_frame, text="⏸️", command=self.pausar, state="disabled", width=4)
        self.btn_pausar.grid(row=0, column=1, padx=2)

        self.btn_detener = ttk.Button(btn_control_frame, text="⏹️", command=self.detener, state="disabled", width=4)
        self.btn_detener.grid(row=0, column=2, padx=2)

        self.btn_anterior = ttk.Button(btn_control_frame, text="⏮️", command=self.segmento_anterior, state="disabled", width=4)
        self.btn_anterior.grid(row=0, column=3, padx=2)

        self.btn_siguiente = ttk.Button(btn_control_frame, text="⏭️", command=self.segmento_siguiente, state="disabled", width=4)
        self.btn_siguiente.grid(row=0, column=4, padx=2)

        # Control de velocidad
        velocidad_frame = ttk.Frame(control_frame)
        velocidad_frame.pack(fill="x", pady=5)

        ttk.Label(velocidad_frame, text="Velocidad:").pack(side="left")
        ttk.Scale(velocidad_frame, from_=0.25, to=2.0, variable=self.velocidad, orient="horizontal",
                 command=self.cambiar_velocidad).pack(side="left", fill="x", expand=True, padx=5)
        self.label_velocidad = ttk.Label(velocidad_frame, text="1.0x")
        self.label_velocidad.pack(side="right")

        # Botones de velocidad rápida
        vel_buttons_frame = ttk.Frame(control_frame)
        vel_buttons_frame.pack()

        for vel in [0.5, 0.75, 1.0, 1.25, 1.5, 2.0]:
            ttk.Button(vel_buttons_frame, text=f"{vel}x",
                      command=lambda v=vel: self.velocidad.set(v), width=6).pack(side="left", padx=1)

        # Configuración de repeticiones
        repeat_frame = ttk.LabelFrame(parent, text="🔄 Repeticiones", padding="10")
        repeat_frame.pack(fill="x", padx=5, pady=5)

        # Intervalo
        ttk.Label(repeat_frame, text="Cada:").grid(row=0, column=0, sticky="w")
        ttk.Entry(repeat_frame, textvariable=self.intervalo_segundos, width=8).grid(row=0, column=1, padx=5)
        ttk.Label(repeat_frame, text="segundos").grid(row=0, column=2)

        # Repeticiones
        ttk.Label(repeat_frame, text="Repetir:").grid(row=1, column=0, sticky="w")
        ttk.Entry(repeat_frame, textvariable=self.repeticiones, width=8).grid(row=1, column=1, padx=5)
        ttk.Label(repeat_frame, text="veces").grid(row=1, column=2)

        # Botones rápidos de tiempo
        time_buttons = ttk.Frame(repeat_frame)
        time_buttons.grid(row=2, column=0, columnspan=3, pady=5)

        for tiempo in [10, 20, 30, 60, 120]:
            ttk.Button(time_buttons, text=f"{tiempo}s",
                      command=lambda t=tiempo: self.intervalo_segundos.set(t), width=6).pack(side="left", padx=1)

        # Loop personalizado
        loop_frame = ttk.LabelFrame(parent, text="🔁 Loop Personalizado", padding="10")
        loop_frame.pack(fill="x", padx=5, pady=5)

        ttk.Checkbutton(loop_frame, text="Activar Loop", variable=self.loop_activo).pack(anchor="w")

        loop_controls = ttk.Frame(loop_frame)
        loop_controls.pack(fill="x", pady=5)

        ttk.Button(loop_controls, text="📍 Marcar Inicio", command=self.marcar_inicio_loop).pack(side="left", padx=2)
        ttk.Button(loop_controls, text="🏁 Marcar Fin", command=self.marcar_fin_loop).pack(side="left", padx=2)
        ttk.Button(loop_controls, text="🗑️ Limpiar", command=self.limpiar_loop).pack(side="left", padx=2)

        self.label_loop = ttk.Label(loop_frame, text="Sin loop definido")
        self.label_loop.pack(anchor="w")

        # Marcadores
        bookmarks_frame = ttk.LabelFrame(parent, text="📖 Marcadores", padding="10")
        bookmarks_frame.pack(fill="x", padx=5, pady=5)

        bookmark_controls = ttk.Frame(bookmarks_frame)
        bookmark_controls.pack(fill="x")

        ttk.Button(bookmark_controls, text="➕ Agregar", command=self.agregar_marcador).pack(side="left", padx=2)
        ttk.Button(bookmark_controls, text="🗑️ Eliminar", command=self.eliminar_marcador).pack(side="left", padx=2)

        # Lista de marcadores
        self.listbox_marcadores = tk.Listbox(bookmarks_frame, height=4)
        self.listbox_marcadores.pack(fill="x", pady=5)
        self.listbox_marcadores.bind('<Double-1>', self.ir_a_marcador)

        # Grabación
        record_frame = ttk.LabelFrame(parent, text="🎙️ Grabación", padding="10")
        record_frame.pack(fill="x", padx=5, pady=5)

        self.btn_grabar = ttk.Button(record_frame, text="🔴 Grabar Práctica", command=self.toggle_grabacion)
        self.btn_grabar.pack(side="left", padx=2)

        self.btn_guardar_grabacion = ttk.Button(record_frame, text="💾 Guardar", command=self.guardar_grabacion, state="disabled")
        self.btn_guardar_grabacion.pack(side="left", padx=2)

        # Estado y progreso
        status_frame = ttk.LabelFrame(parent, text="📊 Estado", padding="10")
        status_frame.pack(fill="x", padx=5, pady=5)

        self.label_estado = ttk.Label(status_frame, text="Listo")
        self.label_estado.pack(anchor="w")

        self.label_tiempo = ttk.Label(status_frame, text="")
        self.label_tiempo.pack(anchor="w")

        self.label_subtitulo = ttk.Label(status_frame, text="", foreground="blue", font=("Arial", 10, "bold"))
        self.label_subtitulo.pack(anchor="w")

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=5)

    def crear_visualizador(self, parent):
        # Frame para el visualizador de onda
        viz_frame = ttk.LabelFrame(parent, text="📈 Visualizador de Onda", padding="10")
        viz_frame.pack(fill="both", expand=True)

        # Crear figura de matplotlib
        self.fig = Figure(figsize=(10, 6), facecolor='#2b2b2b')
        self.ax = self.fig.add_subplot(111, facecolor='#1e1e1e')

        self.canvas = FigureCanvasTkAgg(self.fig, viz_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Configurar eventos del canvas
        self.canvas.mpl_connect('button_press_event', self.on_waveform_click)

        # Inicializar visualización vacía
        self.ax.set_title("Selecciona un archivo de audio", color='white')
        self.ax.set_xlabel("Tiempo (s)", color='white')
        self.ax.set_ylabel("Amplitud", color='white')
        self.ax.tick_params(colors='white')
        self.canvas.draw()

    def crear_tab_configuracion(self):
        # Configuraciones generales
        general_frame = ttk.LabelFrame(self.tab_config, text="🔧 General", padding="10")
        general_frame.pack(fill="x", padx=10, pady=5)

        ttk.Checkbutton(general_frame, text="🌙 Modo Oscuro", variable=self.modo_oscuro,
                       command=self.aplicar_tema).pack(anchor="w")
        ttk.Checkbutton(general_frame, text="🔀 Modo Aleatorio", variable=self.modo_aleatorio).pack(anchor="w")
        ttk.Checkbutton(general_frame, text="⏭️ Saltar Silencios", variable=self.saltar_silencios).pack(anchor="w")

        # Perfiles
        profiles_frame = ttk.LabelFrame(self.tab_config, text="👤 Perfiles", padding="10")
        profiles_frame.pack(fill="x", padx=10, pady=5)

        profile_controls = ttk.Frame(profiles_frame)
        profile_controls.pack(fill="x")

        ttk.Label(profile_controls, text="Perfil actual:").pack(side="left")
        self.combo_perfiles = ttk.Combobox(profile_controls, values=list(self.perfiles.keys()))
        self.combo_perfiles.pack(side="left", padx=5)
        self.combo_perfiles.bind('<<ComboboxSelected>>', self.cambiar_perfil)

        ttk.Button(profile_controls, text="💾 Guardar", command=self.guardar_perfil).pack(side="right", padx=2)
        ttk.Button(profile_controls, text="🗑️ Eliminar", command=self.eliminar_perfil).pack(side="right", padx=2)
        ttk.Button(profile_controls, text="➕ Nuevo", command=self.nuevo_perfil).pack(side="right", padx=2)

        # Atajos de teclado
        shortcuts_frame = ttk.LabelFrame(self.tab_config, text="⌨️ Atajos de Teclado", padding="10")
        shortcuts_frame.pack(fill="both", expand=True, padx=10, pady=5)

        shortcuts_text = \"\"\"\n🎮 CONTROLES:\n• Espacio: Reproducir/Pausar\n• Ctrl+S: Detener\n• Ctrl+O: Abrir archivo\n• Ctrl+R: Grabar/Detener grabación\n\n🔄 NAVEGACIÓN:\n• ← →: Retroceder/Avanzar 5 segundos\n• Ctrl+← →: Segmento anterior/siguiente\n• Ctrl+M: Agregar marcador\n• Ctrl+L: Toggle loop\n\n⚡ VELOCIDAD:\n• +/-: Aumentar/Disminuir velocidad\n• 1-6: Velocidades predefinidas (0.5x-2.0x)\n\n🎛️ VOLUMEN:\n• ↑↓: Subir/Bajar volumen\"\"\"\n        \n        ttk.Label(shortcuts_frame, text=shortcuts_text, justify=\"left\").pack(anchor=\"w\")\n        \n    def crear_tab_estadisticas(self):\n        # Estadísticas de uso\n        stats_frame = ttk.LabelFrame(self.tab_stats, text=\"📈 Estadísticas de Uso\", padding=\"10\")\n        stats_frame.pack(fill=\"x\", padx=10, pady=5)\n        \n        self.labels_stats = {}\n        \n        # Crear labels para estadísticas\n        stats_items = [\n            (\"🕐 Tiempo total de reproducción:\", \"tiempo_total_reproduccion\"),\n            (\"🔢 Segmentos reproducidos:\", \"segmentos_reproducidos\"),\n            (\"🔄 Repeticiones totales:\", \"repeticiones_totales\"),\n            (\"📚 Sesiones de estudio:\", \"sesiones_estudio\")\n        ]\n        \n        for i, (texto, key) in enumerate(stats_items):\n            ttk.Label(stats_frame, text=texto).grid(row=i, column=0, sticky=\"w\", pady=2)\n            self.labels_stats[key] = ttk.Label(stats_frame, text=\"0\")\n            self.labels_stats[key].grid(row=i, column=1, sticky=\"w\", padx=10)\n        \n        # Botones de estadísticas\n        ttk.Button(stats_frame, text=\"🔄 Actualizar\", command=self.actualizar_stats).grid(row=len(stats_items), column=0, pady=10)\n        ttk.Button(stats_frame, text=\"🗑️ Limpiar\", command=self.limpiar_stats).grid(row=len(stats_items), column=1, pady=10)\n        \n        # Historial de archivos\n        history_frame = ttk.LabelFrame(self.tab_stats, text=\"📁 Historial de Archivos\", padding=\"10\")\n        history_frame.pack(fill=\"both\", expand=True, padx=10, pady=5)\n        \n        self.listbox_historial = tk.Listbox(history_frame)\n        self.listbox_historial.pack(fill=\"both\", expand=True)\n        self.listbox_historial.bind('<Double-1>', self.abrir_desde_historial)\n        \n    def crear_tab_ecualizador(self):\n        # Ecualizador\n        eq_frame = ttk.LabelFrame(self.tab_eq, text=\"🎛️ Ecualizador\", padding=\"10\")\n        eq_frame.pack(fill=\"x\", padx=10, pady=10)\n        \n        # Controles de frecuencia\n        freq_controls = [\n            (\"🔊 Graves (100Hz)\", self.eq_graves, -20, 20),\n            (\"🔉 Medios (1kHz)\", self.eq_medios, -20, 20),\n            (\"🔈 Agudos (10kHz)\", self.eq_agudos, -20, 20)\n        ]\n        \n        for i, (label, var, min_val, max_val) in enumerate(freq_controls):\n            ttk.Label(eq_frame, text=label).grid(row=i, column=0, sticky=\"w\", pady=5)\n            ttk.Scale(eq_frame, from_=min_val, to=max_val, variable=var, orient=\"horizontal\",\n                     command=lambda val, v=var: self.aplicar_ecualizador()).grid(row=i, column=1, sticky=\"ew\", padx=10)\n            ttk.Label(eq_frame, textvariable=var).grid(row=i, column=2)\n        \n        eq_frame.columnconfigure(1, weight=1)\n        \n        # Presets de ecualizador\n        presets_frame = ttk.Frame(eq_frame)\n        presets_frame.grid(row=len(freq_controls), column=0, columnspan=3, pady=10)\n        \n        presets = [\n            (\"🎵 Normal\", (0, 0, 0)),\n            (\"🎤 Voz\", (-5, 10, 5)),\n            (\"🎸 Rock\", (8, 3, 8)),\n            (\"🎼 Clásica\", (5, 0, 7)),\n            (\"🎧 Estudio\", (0, 5, 0))\n        ]\n        \n        for texto, (graves, medios, agudos) in presets:\n            ttk.Button(presets_frame, text=texto, \n                      command=lambda g=graves, m=medios, a=agudos: self.aplicar_preset_eq(g, m, a)).pack(side=\"left\", padx=2)\n        \n        # Filtros adicionales\n        filters_frame = ttk.LabelFrame(self.tab_eq, text=\"🔧 Filtros\", padding=\"10\")\n        filters_frame.pack(fill=\"x\", padx=10, pady=10)\n        \n        ttk.Button(filters_frame, text=\"🔇 Normalizar\", command=self.normalizar_audio).pack(side=\"left\", padx=5)\n        ttk.Button(filters_frame, text=\"🔊 Amplificar\", command=self.amplificar_audio).pack(side=\"left\", padx=5)\n        ttk.Button(filters_frame, text=\"🔄 Restaurar Original\", command=self.restaurar_audio_original).pack(side=\"left\", padx=5)\n    \n    def seleccionar_archivo(self):\n        filetypes = [\n            (\"Archivos de Audio\", \"*.mp3 *.wav *.ogg *.m4a *.flac *.aac\"),\n            (\"MP3\", \"*.mp3\"),\n            (\"WAV\", \"*.wav\"),\n            (\"Todos los archivos\", \"*.*\")\n        ]\n        \n        archivo = filedialog.askopenfilename(\n            title=\"Seleccionar archivo de audio\",\n            filetypes=filetypes\n        )\n        \n        if archivo:\n            self.cargar_audio(archivo)\n    \n    def cargar_audio(self, archivo):\n        try:\n            self.archivo_audio = archivo\n            nombre_archivo = os.path.basename(archivo)\n            self.label_archivo.config(text=nombre_archivo)\n            \n            # Cargar audio\n            self.audio_segment = AudioSegment.from_file(archivo)\n            self.audio_original = self.audio_segment  # Guardar original\n            self.duracion_total = len(self.audio_segment) / 1000\n            \n            # Actualizar interfaz\n            minutos = int(self.duracion_total // 60)\n            segundos = int(self.duracion_total % 60)\n            self.label_tiempo.config(text=f\"Duración: {minutos}:{segundos:02d}\")\n            self.label_estado.config(text=\"Archivo cargado correctamente\")\n            \n            # Habilitar controles\n            self.btn_reproducir.config(state=\"normal\")\n            self.btn_anterior.config(state=\"normal\")\n            self.btn_siguiente.config(state=\"normal\")\n            \n            # Cargar visualización de onda\n            self.cargar_waveform()\n            \n            # Agregar al historial\n            self.agregar_al_historial(archivo)\n            \n            # Iniciar nueva sesión\n            self.estadisticas['tiempo_inicio_sesion'] = datetime.now()\n            self.estadisticas['sesiones_estudio'] += 1\n            \n        except Exception as e:\n            messagebox.showerror(\"Error\", f\"No se pudo cargar el archivo: {str(e)}\")\n    \n    def cargar_waveform(self):\n        if not self.audio_segment:\n            return\n        \n        try:\n            # Convertir a numpy array para visualización\n            samples = self.audio_segment.get_array_of_samples()\n            if self.audio_segment.channels == 2:\n                samples = np.array(samples).reshape((-1, 2))\n                samples = samples.mean(axis=1)  # Convertir a mono para visualización\n            else:\n                samples = np.array(samples)\n            \n            # Reducir resolución para mejor rendimiento\n            if len(samples) > 100000:\n                step = len(samples) // 100000\n                samples = samples[::step]\n            \n            # Crear timeline\n            tiempo = np.linspace(0, self.duracion_total, len(samples))\n            \n            # Limpiar y dibujar\n            self.ax.clear()\n            self.ax.plot(tiempo, samples, color='#00ff41', linewidth=0.5)\n            self.ax.set_title(f\"🎵 {os.path.basename(self.archivo_audio)}\", color='white')\n            self.ax.set_xlabel(\"Tiempo (s)\", color='white')\n            self.ax.set_ylabel(\"Amplitud\", color='white')\n            self.ax.tick_params(colors='white')\n            self.ax.set_facecolor('#1e1e1e')\n            \n            # Marcar segmentos\n            self.marcar_segmentos_en_waveform()\n            \n            self.canvas.draw()\n            \n        except Exception as e:\n            print(f\"Error al cargar waveform: {e}\")\n    \n    def marcar_segmentos_en_waveform(self):\n        if not self.audio_segment:\n            return\n        \n        intervalo = self.intervalo_segundos.get()\n        \n        # Marcar líneas de segmentos\n        for i in range(0, int(self.duracion_total), intervalo):\n            self.ax.axvline(x=i, color='yellow', alpha=0.3, linestyle='--')\n        \n        # Marcar loop si está definido\n        if self.loop_activo.get() and self.loop_fin > self.loop_inicio:\n            self.ax.axvspan(self.loop_inicio, self.loop_fin, alpha=0.2, color='blue')\n        \n        # Marcar marcadores\n        for marcador in self.marcadores:\n            tiempo = marcador['tiempo']\n            self.ax.axvline(x=tiempo, color='red', alpha=0.7, linestyle='-', linewidth=2)\n    \n    def on_waveform_click(self, event):\n        if event.inaxes != self.ax or not self.audio_segment:\n            return\n        \n        tiempo_click = event.xdata\n        if tiempo_click is None:\n            return\n        \n        # Si estamos seleccionando loop\n        if self.seleccionando_loop:\n            if not hasattr(self, 'loop_temp_inicio'):\n                self.loop_temp_inicio = tiempo_click\n                self.label_estado.config(text=f\"Loop inicio: {tiempo_click:.1f}s - Haz clic para marcar fin\")\n            else:\n                self.loop_inicio = min(self.loop_temp_inicio, tiempo_click)\n                self.loop_fin = max(self.loop_temp_inicio, tiempo_click)\n                self.seleccionando_loop = False\n                delattr(self, 'loop_temp_inicio')\n                self.actualizar_label_loop()\n                self.cargar_waveform()  # Redibujar con loop marcado\n        else:\n            # Saltar a la posición clickeada\n            self.saltar_a_posicion(tiempo_click)\n    \n    def reproducir(self):\n        if not self.archivo_audio:\n            messagebox.showwarning(\"Advertencia\", \"Por favor selecciona un archivo de audio primero\")\n            return\n        \n        if self.pausado:\n            pygame.mixer.music.unpause()\n            self.pausado = False\n            self.label_estado.config(text=\"Reproduciendo (reanudado)\")\n        else:\n            self.reproduciendo = True\n            self.hilo_reproduccion = threading.Thread(target=self.reproducir_con_repeticiones)\n            self.hilo_reproduccion.daemon = True\n            self.hilo_reproduccion.start()\n        \n        self.btn_reproducir.config(state=\"disabled\")\n        self.btn_pausar.config(state=\"normal\")\n        self.btn_detener.config(state=\"normal\")\n    \n    def pausar(self):\n        if self.reproduciendo:\n            pygame.mixer.music.pause()\n            self.pausado = True\n            self.label_estado.config(text=\"Pausado\")\n            self.btn_reproducir.config(state=\"normal\")\n            self.btn_pausar.config(state=\"disabled\")\n    \n    def detener(self):\n        self.reproduciendo = False\n        self.pausado = False\n        pygame.mixer.music.stop()\n        self.posicion_actual = 0\n        self.progress_var.set(0)\n        \n        self.label_estado.config(text=\"Detenido\")\n        self.btn_reproducir.config(state=\"normal\")\n        self.btn_pausar.config(state=\"disabled\")\n        self.btn_detener.config(state=\"disabled\")\n    \n    def reproducir_con_repeticiones(self):\n        try:\n            intervalo_ms = self.intervalo_segundos.get() * 1000\n            repeticiones = self.repeticiones.get()\n            velocidad = self.velocidad.get()\n            \n            # Aplicar loop si está activo\n            if self.loop_activo.get() and self.loop_fin > self.loop_inicio:\n                inicio_loop = int(self.loop_inicio * 1000)\n                fin_loop = int(self.loop_fin * 1000)\n                audio_a_reproducir = self.audio_segment[inicio_loop:fin_loop]\n                self.posicion_actual = inicio_loop\n            else:\n                audio_a_reproducir = self.audio_segment\n                self.posicion_actual = 0\n            \n            segmentos_orden = list(range(0, len(audio_a_reproducir), intervalo_ms))\n            \n            # Modo aleatorio\n            if self.modo_aleatorio.get():\n                random.shuffle(segmentos_orden)\n            \n            for inicio in segmentos_orden:\n                if not self.reproduciendo:\n                    break\n                \n                fin = min(inicio + intervalo_ms, len(audio_a_reproducir))\n                segmento = audio_a_reproducir[inicio:fin]\n                \n                # Saltar silencios si está activado\n                if self.saltar_silencios.get() and self.es_silencio(segmento):\n                    continue\n                \n                # Aplicar velocidad\n                if velocidad != 1.0:\n                    segmento = segmento.speedup(playback_speed=velocidad)\n                \n                # Actualizar estado\n                tiempo_actual = (self.posicion_actual + inicio) / 1000\n                self.actualizar_estado_reproduccion(tiempo_actual, repeticiones)\n                \n                # Reproducir segmento\n                for rep in range(repeticiones):\n                    if not self.reproduciendo:\n                        break\n                    \n                    self.reproducir_segmento(segmento)\n                    self.estadisticas['repeticiones_totales'] += 1\n                    \n                    while pygame.mixer.music.get_busy() and self.reproduciendo:\n                        if self.pausado:\n                            while self.pausado and self.reproduciendo:\n                                time.sleep(0.1)\n                        \n                        # Actualizar subtítulos\n                        self.actualizar_subtitulos(tiempo_actual)\n                        time.sleep(0.1)\n                \n                self.estadisticas['segmentos_reproducidos'] += 1\n            \n            if self.reproduciendo:\n                self.root.after(0, lambda: self.label_estado.config(text=\"Reproducción completada\"))\n                self.root.after(0, self.detener)\n        \n        except Exception as e:\n            self.root.after(0, lambda: messagebox.showerror(\"Error\", f\"Error durante la reproducción: {str(e)}\"))\n            self.root.after(0, self.detener)\n    \n    def reproducir_segmento(self, segmento):\n        temp_file = \"temp_segment.wav\"\n        segmento.export(temp_file, format=\"wav\")\n        \n        pygame.mixer.music.load(temp_file)\n        pygame.mixer.music.set_volume(self.volumen.get())\n        pygame.mixer.music.play()\n        \n        # Limpiar archivo temporal cuando termine\n        threading.Timer(len(segmento) / 1000 + 1, lambda: self.limpiar_temp_file(temp_file)).start()\n    \n    def limpiar_temp_file(self, filename):\n        try:\n            if os.path.exists(filename):\n                os.remove(filename)\n        except:\n            pass\n    \n    def es_silencio(self, segmento, threshold=-40):\n        return segmento.dBFS < threshold\n    \n    def actualizar_estado_reproduccion(self, tiempo_actual, repeticiones):\n        minutos = int(tiempo_actual // 60)\n        segundos = int(tiempo_actual % 60)\n        \n        estado = f\"🎵 Reproduciendo {minutos}:{segundos:02d} - {repeticiones} reps\"\n        self.root.after(0, lambda: self.label_estado.config(text=estado))\n        \n        # Actualizar progreso\n        if self.duracion_total > 0:\n            progreso = (tiempo_actual / self.duracion_total) * 100\n            self.root.after(0, lambda: self.progress_var.set(progreso))\n    \n    def cambiar_velocidad(self, valor):\n        velocidad = float(valor)\n        self.label_velocidad.config(text=f\"{velocidad:.2f}x\")\n    \n    def segmento_anterior(self):\n        if not self.audio_segment:\n            return\n        \n        intervalo = self.intervalo_segundos.get()\n        nueva_posicion = max(0, self.posicion_actual - intervalo * 1000)\n        self.saltar_a_posicion(nueva_posicion / 1000)\n    \n    def segmento_siguiente(self):\n        if not self.audio_segment:\n            return\n        \n        intervalo = self.intervalo_segundos.get()\n        nueva_posicion = min(len(self.audio_segment), self.posicion_actual + intervalo * 1000)\n        self.saltar_a_posicion(nueva_posicion / 1000)\n    \n    def saltar_a_posicion(self, tiempo_segundos):\n        self.posicion_actual = tiempo_segundos * 1000\n        \n        if self.reproduciendo:\n            # Reiniciar reproducción desde nueva posición\n            self.detener()\n            self.reproducir()\n    \n    def marcar_inicio_loop(self):\n        if not self.audio_segment:\n            return\n        \n        self.loop_inicio = self.posicion_actual / 1000\n        self.actualizar_label_loop()\n        self.cargar_waveform()\n    \n    def marcar_fin_loop(self):\n        if not self.audio_segment:\n            return\n        \n        self.loop_fin = self.posicion_actual / 1000\n        self.actualizar_label_loop()\n        self.cargar_waveform()\n    \n    def limpiar_loop(self):\n        self.loop_inicio = 0\n        self.loop_fin = 0\n        self.loop_activo.set(False)\n        self.actualizar_label_loop()\n        self.cargar_waveform()\n    \n    def actualizar_label_loop(self):\n        if self.loop_fin > self.loop_inicio:\n            inicio_min = int(self.loop_inicio // 60)\n            inicio_seg = int(self.loop_inicio % 60)\n            fin_min = int(self.loop_fin // 60)\n            fin_seg = int(self.loop_fin % 60)\n            \n            texto = f\"Loop: {inicio_min}:{inicio_seg:02d} - {fin_min}:{fin_seg:02d}\"\n            self.label_loop.config(text=texto)\n        else:\n            self.label_loop.config(text=\"Sin loop definido\")\n    \n    def agregar_marcador(self):\n        if not self.audio_segment:\n            return\n        \n        tiempo = self.posicion_actual / 1000\n        nombre = f\"Marcador {len(self.marcadores) + 1}\"\n        \n        # Diálogo para nombre del marcador\n        dialogo = tk.Toplevel(self.root)\n        dialogo.title(\"Nuevo Marcador\")\n        dialogo.geometry(\"300x100\")\n        \n        tk.Label(dialogo, text=\"Nombre del marcador:\").pack(pady=5)\n        entry_nombre = tk.Entry(dialogo, width=30)\n        entry_nombre.pack(pady=5)\n        entry_nombre.insert(0, nombre)\n        entry_nombre.select_range(0, tk.END)\n        entry_nombre.focus()\n        \n        def guardar_marcador():\n            nombre_final = entry_nombre.get() or nombre\n            marcador = {\n                'nombre': nombre_final,\n                'tiempo': tiempo\n            }\n            self.marcadores.append(marcador)\n            self.actualizar_lista_marcadores()\n            self.cargar_waveform()\n            dialogo.destroy()\n        \n        tk.Button(dialogo, text=\"Guardar\", command=guardar_marcador).pack(pady=5)\n        \n        dialogo.bind('<Return>', lambda e: guardar_marcador())\n    \n    def eliminar_marcador(self):\n        seleccion = self.listbox_marcadores.curselection()\n        if seleccion:\n            indice = seleccion[0]\n            del self.marcadores[indice]\n            self.actualizar_lista_marcadores()\n            self.cargar_waveform()\n    \n    def actualizar_lista_marcadores(self):\n        self.listbox_marcadores.delete(0, tk.END)\n        for marcador in self.marcadores:\n            tiempo = marcador['tiempo']\n            minutos = int(tiempo // 60)\n            segundos = int(tiempo % 60)\n            texto = f\"{marcador['nombre']} - {minutos}:{segundos:02d}\"\n            self.listbox_marcadores.insert(tk.END, texto)\n    \n    def ir_a_marcador(self, event):\n        seleccion = self.listbox_marcadores.curselection()\n        if seleccion:\n            indice = seleccion[0]\n            tiempo = self.marcadores[indice]['tiempo']\n            self.saltar_a_posicion(tiempo)\n    \n    def toggle_grabacion(self):\n        if not self.grabando:\n            self.iniciar_grabacion()\n        else:\n            self.detener_grabacion()\n    \n    def iniciar_grabacion(self):\n        self.grabando = True\n        self.grabacion_frames = []\n        \n        self.btn_grabar.config(text=\"🔴 Grabando...\", state=\"disabled\")\n        self.btn_guardar_grabacion.config(state=\"normal\")\n        \n        # Configuración de grabación\n        self.formato = pyaudio.paInt16\n        self.canales = 1\n        self.rate = 44100\n        self.chunk = 1024\n        \n        self.stream = self.pyaudio_instance.open(\n            format=self.formato,\n            channels=self.canales,\n            rate=self.rate,\n            input=True,\n            frames_per_buffer=self.chunk\n        )\n        \n        self.hilo_grabacion = threading.Thread(target=self.grabar_audio)\n        self.hilo_grabacion.daemon = True\n        self.hilo_grabacion.start()\n        \n        self.label_estado.config(text=\"🎙️ Grabando práctica...\")\n    \n    def grabar_audio(self):\n        while self.grabando:\n            try:\n                data = self.stream.read(self.chunk)\n                self.grabacion_frames.append(data)\n            except Exception as e:\n                print(f\"Error en grabación: {e}\")\n                break\n    \n    def detener_grabacion(self):\n        self.grabando = False\n        \n        if hasattr(self, 'stream'):\n            self.stream.stop_stream()\n            self.stream.close()\n        \n        self.btn_grabar.config(text=\"🎙️ Grabar Práctica\", state=\"normal\")\n        self.label_estado.config(text=\"Grabación detenida\")\n    \n    def guardar_grabacion(self):\n        if not hasattr(self, 'grabacion_frames') or not self.grabacion_frames:\n            messagebox.showwarning(\"Advertencia\", \"No hay grabación para guardar\")\n            return\n        \n        archivo = filedialog.asksaveasfilename(\n            defaultextension=\".wav\",\n            filetypes=[(\"WAV files\", \"*.wav\"), (\"All files\", \"*.*\")],\n            title=\"Guardar grabación\"\n        )\n        \n        if archivo:\n            try:\n                wf = wave.open(archivo, 'wb')\n                wf.setnchannels(self.canales)\n                wf.setsampwidth(self.pyaudio_instance.get_sample_size(self.formato))\n                wf.setframerate(self.rate)\n                wf.writeframes(b''.join(self.grabacion_frames))\n                wf.close()\n                \n                messagebox.showinfo(\"Éxito\", f\"Grabación guardada en: {archivo}\")\n                self.btn_guardar_grabacion.config(state=\"disabled\")\n                \n            except Exception as e:\n                messagebox.showerror(\"Error\", f\"No se pudo guardar la grabación: {str(e)}\")\n    \n    def cargar_subtitulos(self):\n        archivo = filedialog.askopenfilename(\n            title=\"Seleccionar archivo de subtítulos\",\n            filetypes=[(\"Archivos SRT\", \"*.srt\"), (\"Todos los archivos\", \"*.*\")]\n        )\n        \n        if archivo:\n            try:\n                self.subtitulos = self.parsear_srt(archivo)\n                messagebox.showinfo(\"Éxito\", f\"Cargados {len(self.subtitulos)} subtítulos\")\n            except Exception as e:\n                messagebox.showerror(\"Error\", f\"No se pudieron cargar los subtítulos: {str(e)}\")\n    \n    def parsear_srt(self, archivo):\n        subtitulos = []\n        \n        with open(archivo, 'r', encoding='utf-8') as f:\n            contenido = f.read()\n        \n        bloques = contenido.strip().split('\\n\\n')\n        \n        for bloque in bloques:\n            lineas = bloque.strip().split('\\n')\n            if len(lineas) >= 3:\n                tiempo_linea = lineas[1]\n                texto = ' '.join(lineas[2:])\n                \n                # Parsear tiempo\n                tiempos = tiempo_linea.split(' --> ')\n                inicio = self.tiempo_srt_a_segundos(tiempos[0])\n                fin = self.tiempo_srt_a_segundos(tiempos[1])\n                \n                subtitulos.append({\n                    'inicio': inicio,\n                    'fin': fin,\n                    'texto': texto\n                })\n        \n        return subtitulos\n    \n    def tiempo_srt_a_segundos(self, tiempo_str):\n        # Formato: 00:00:00,000\n        tiempo_str = tiempo_str.replace(',', '.')\n        partes = tiempo_str.split(':')\n        horas = int(partes[0])\n        minutos = int(partes[1])\n        segundos = float(partes[2])\n        \n        return horas * 3600 + minutos * 60 + segundos\n    \n    def actualizar_subtitulos(self, tiempo_actual):\n        for subtitulo in self.subtitulos:\n            if subtitulo['inicio'] <= tiempo_actual <= subtitulo['fin']:\n                if self.subtitulo_actual != subtitulo['texto']:\n                    self.subtitulo_actual = subtitulo['texto']\n                    self.root.after(0, lambda: self.label_subtitulo.config(text=self.subtitulo_actual))\n                return\n        \n        if self.subtitulo_actual:\n            self.subtitulo_actual = \"\"\n            self.root.after(0, lambda: self.label_subtitulo.config(text=\"\"))\n    \n    def exportar_segmento_actual(self):\n        if not self.audio_segment:\n            messagebox.showwarning(\"Advertencia\", \"No hay audio cargado\")\n            return\n        \n        intervalo_ms = self.intervalo_segundos.get() * 1000\n        inicio = int(self.posicion_actual)\n        fin = min(inicio + intervalo_ms, len(self.audio_segment))\n        \n        segmento = self.audio_segment[inicio:fin]\n        \n        archivo = filedialog.asksaveasfilename(\n            defaultextension=\".mp3\",\n            filetypes=[(\"MP3 files\", \"*.mp3\"), (\"WAV files\", \"*.wav\"), (\"All files\", \"*.*\")],\n            title=\"Exportar segmento\"\n        )\n        \n        if archivo:\n            try:\n                formato = \"mp3\" if archivo.endswith(\".mp3\") else \"wav\"\n                segmento.export(archivo, format=formato)\n                messagebox.showinfo(\"Éxito\", f\"Segmento exportado: {archivo}\")\n            except Exception as e:\n                messagebox.showerror(\"Error\", f\"No se pudo exportar: {str(e)}\")\n    \n    def aplicar_ecualizador(self):\n        if not self.audio_original:\n            return\n        \n        try:\n            # Aplicar filtros basados en las configuraciones del ecualizador\n            audio_procesado = self.audio_original\n            \n            # Filtros de frecuencia (simplificado)\n            if self.eq_graves.get() != 0:\n                if self.eq_graves.get() > 0:\n                    audio_procesado = audio_procesado.low_pass_filter(200)\n                else:\n                    audio_procesado = audio_procesado.high_pass_filter(200)\n            \n            if self.eq_agudos.get() != 0:\n                if self.eq_agudos.get() > 0:\n                    audio_procesado = audio_procesado.high_pass_filter(2000)\n                else:\n                    audio_procesado = audio_procesado.low_pass_filter(2000)\n            \n            self.audio_segment = audio_procesado\n            \n        except Exception as e:\n            print(f\"Error al aplicar ecualizador: {e}\")\n    \n    def aplicar_preset_eq(self, graves, medios, agudos):\n        self.eq_graves.set(graves)\n        self.eq_medios.set(medios)\n        self.eq_agudos.set(agudos)\n        self.aplicar_ecualizador()\n    \n    def normalizar_audio(self):\n        if self.audio_segment:\n            self.audio_segment = normalize(self.audio_segment)\n            messagebox.showinfo(\"Éxito\", \"Audio normalizado\")\n    \n    def amplificar_audio(self):\n        if self.audio_segment:\n            ganancia = tk.simpledialog.askfloat(\"Amplificar\", \"Ganancia en dB:\", initialvalue=6.0)\n            if ganancia is not None:\n                self.audio_segment = self.audio_segment + ganancia\n                messagebox.showinfo(\"Éxito\", f\"Audio amplificado +{ganancia}dB\")\n    \n    def restaurar_audio_original(self):\n        if self.audio_original:\n            self.audio_segment = self.audio_original\n            self.eq_graves.set(0)\n            self.eq_medios.set(0)\n            self.eq_agudos.set(0)\n            messagebox.showinfo(\"Éxito\", \"Audio restaurado al original\")\n    \n    def actualizar_stats(self):\n        if self.estadisticas['tiempo_inicio_sesion']:\n            tiempo_sesion = datetime.now() - self.estadisticas['tiempo_inicio_sesion']\n            self.estadisticas['tiempo_total_reproduccion'] += tiempo_sesion.total_seconds()\n        \n        # Actualizar labels\n        tiempo_total = self.estadisticas['tiempo_total_reproduccion']\n        horas = int(tiempo_total // 3600)\n        minutos = int((tiempo_total % 3600) // 60)\n        \n        self.labels_stats['tiempo_total_reproduccion'].config(text=f\"{horas}h {minutos}m\")\n        self.labels_stats['segmentos_reproducidos'].config(text=str(self.estadisticas['segmentos_reproducidos']))\n        self.labels_stats['repeticiones_totales'].config(text=str(self.estadisticas['repeticiones_totales']))\n        self.labels_stats['sesiones_estudio'].config(text=str(self.estadisticas['sesiones_estudio']))\n    \n    def limpiar_stats(self):\n        self.estadisticas = {\n            'tiempo_total_reproduccion': 0,\n            'segmentos_reproducidos': 0,\n            'repeticiones_totales': 0,\n            'sesiones_estudio': 0,\n            'tiempo_inicio_sesion': None\n        }\n        self.actualizar_stats()\n    \n    def agregar_al_historial(self, archivo):\n        self.listbox_historial.insert(0, archivo)\n        \n        # Mantener solo los últimos 10 archivos\n        if self.listbox_historial.size() > 10:\n            self.listbox_historial.delete(10, tk.END)\n    \n    def abrir_desde_historial(self, event):\n        seleccion = self.listbox_historial.curselection()\n        if seleccion:\n            archivo = self.listbox_historial.get(seleccion[0])\n            if os.path.exists(archivo):\n                self.cargar_audio(archivo)\n            else:\n                messagebox.showerror(\"Error\", \"El archivo ya no existe\")\n    \n    def guardar_perfil(self):\n        nombre = tk.simpledialog.askstring(\"Guardar Perfil\", \"Nombre del perfil:\")\n        if nombre:\n            perfil = {\n                'velocidad': self.velocidad.get(),\n                'intervalo_segundos': self.intervalo_segundos.get(),\n                'repeticiones': self.repeticiones.get(),\n                'modo_aleatorio': self.modo_aleatorio.get(),\n                'saltar_silencios': self.saltar_silencios.get(),\n                'eq_graves': self.eq_graves.get(),\n                'eq_medios': self.eq_medios.get(),\n                'eq_agudos': self.eq_agudos.get()\n            }\n            \n            self.perfiles[nombre] = perfil\n            self.combo_perfiles['values'] = list(self.perfiles.keys())\n            self.combo_perfiles.set(nombre)\n            self.perfil_actual = nombre\n            \n            messagebox.showinfo(\"Éxito\", f\"Perfil '{nombre}' guardado\")\n    \n    def cambiar_perfil(self, event):\n        nombre = self.combo_perfiles.get()\n        if nombre in self.perfiles:\n            perfil = self.perfiles[nombre]\n            \n            self.velocidad.set(perfil['velocidad'])\n            self.intervalo_segundos.set(perfil['intervalo_segundos'])\n            self.repeticiones.set(perfil['repeticiones'])\n            self.modo_aleatorio.set(perfil['modo_aleatorio'])\n            self.saltar_silencios.set(perfil['saltar_silencios'])\n            self.eq_graves.set(perfil['eq_graves'])\n            self.eq_medios.set(perfil['eq_medios'])\n            self.eq_agudos.set(perfil['eq_agudos'])\n            \n            self.perfil_actual = nombre\n            self.aplicar_ecualizador()\n    \n    def nuevo_perfil(self):\n        self.combo_perfiles.set(\"\")\n    \n    def eliminar_perfil(self):\n        nombre = self.combo_perfiles.get()\n        if nombre in self.perfiles:\n            del self.perfiles[nombre]\n            self.combo_perfiles['values'] = list(self.perfiles.keys())\n            self.combo_perfiles.set(\"\")\n            messagebox.showinfo(\"Éxito\", f\"Perfil '{nombre}' eliminado\")\n    \n    def aplicar_tema(self):\n        if self.modo_oscuro.get():\n            # Modo oscuro\n            bg_color = '#2b2b2b'\n            fg_color = 'white'\n            select_bg = '#404040'\n        else:\n            # Modo claro\n            bg_color = 'white'\n            fg_color = 'black'\n            select_bg = '#e0e0e0'\n        \n        self.root.configure(bg=bg_color)\n        \n        # Actualizar figura de matplotlib\n        if hasattr(self, 'fig'):\n            color = 'white' if self.modo_oscuro.get() else 'black'\n            bg = '#2b2b2b' if self.modo_oscuro.get() else 'white'\n            ax_bg = '#1e1e1e' if self.modo_oscuro.get() else '#f0f0f0'\n            \n            self.fig.patch.set_facecolor(bg)\n            self.ax.set_facecolor(ax_bg)\n            self.ax.tick_params(colors=color)\n            self.ax.xaxis.label.set_color(color)\n            self.ax.yaxis.label.set_color(color)\n            self.ax.title.set_color(color)\n            self.canvas.draw()\n    \n    def configurar_atajos(self):\n        # Atajos principales\n        self.root.bind('<space>', lambda e: self.reproducir() if not self.reproduciendo or self.pausado else self.pausar())\n        self.root.bind('<Control-s>', lambda e: self.detener())\n        self.root.bind('<Control-o>', lambda e: self.seleccionar_archivo())\n        self.root.bind('<Control-r>', lambda e: self.toggle_grabacion())\n        \n        # Navegación\n        self.root.bind('<Left>', lambda e: self.saltar_a_posicion(max(0, self.posicion_actual/1000 - 5)))\n        self.root.bind('<Right>', lambda e: self.saltar_a_posicion(min(self.duracion_total, self.posicion_actual/1000 + 5)))\n        self.root.bind('<Control-Left>', lambda e: self.segmento_anterior())\n        self.root.bind('<Control-Right>', lambda e: self.segmento_siguiente())\n        \n        # Marcadores y loop\n        self.root.bind('<Control-m>', lambda e: self.agregar_marcador())\n        self.root.bind('<Control-l>', lambda e: self.loop_activo.set(not self.loop_activo.get()))\n        \n        # Velocidades\n        self.root.bind('<plus>', lambda e: self.velocidad.set(min(2.0, self.velocidad.get() + 0.1)))\n        self.root.bind('<minus>', lambda e: self.velocidad.set(max(0.25, self.velocidad.get() - 0.1)))\n        \n        # Velocidades predefinidas\n        velocidades = [0.5, 0.75, 1.0, 1.25, 1.5, 2.0]\n        for i, vel in enumerate(velocidades, 1):\n            self.root.bind(str(i), lambda e, v=vel: self.velocidad.set(v))\n        \n        # Volumen\n        self.root.bind('<Up>', lambda e: self.volumen.set(min(1.0, self.volumen.get() + 0.1)))\n        self.root.bind('<Down>', lambda e: self.volumen.set(max(0.0, self.volumen.get() - 0.1)))\n        \n        # Hacer que la ventana pueda recibir eventos de teclado\n        self.root.focus_set()\n    \n    def cargar_configuracion(self):\n        try:\n            if os.path.exists('config.json'):\n                with open('config.json', 'r') as f:\n                    config = json.load(f)\n                    \n                self.perfiles = config.get('perfiles', {})\n                self.estadisticas = config.get('estadisticas', self.estadisticas)\n                \n                # Cargar configuración del último perfil usado\n                ultimo_perfil = config.get('ultimo_perfil')\n                if ultimo_perfil and ultimo_perfil in self.perfiles:\n                    self.combo_perfiles.set(ultimo_perfil)\n                    self.cambiar_perfil(None)\n        except Exception as e:\n            print(f\"Error al cargar configuración: {e}\")\n    \n    def guardar_configuracion(self):\n        try:\n            config = {\n                'perfiles': self.perfiles,\n                'estadisticas': self.estadisticas,\n                'ultimo_perfil': self.perfil_actual\n            }\n            \n            with open('config.json', 'w') as f:\n                json.dump(config, f, indent=2)\n        except Exception as e:\n            print(f\"Error al guardar configuración: {e}\")\n    \n    def on_closing(self):\n        # Detener reproducción y grabación\n        self.reproduciendo = False\n        self.grabando = False\n        \n        if hasattr(self, 'stream'):\n            try:\n                self.stream.stop_stream()\n                self.stream.close()\n            except:\n                pass\n        \n        # Cerrar pyaudio\n        try:\n            self.pyaudio_instance.terminate()\n        except:\n            pass\n        \n        # Guardar configuración\n        self.guardar_configuracion()\n        \n        # Limpiar archivos temporales\n        temp_files = ['temp_segment.wav']\n        for temp_file in temp_files:\n            if os.path.exists(temp_file):\n                try:\n                    os.remove(temp_file)\n                except:\n                    pass\n        \n        self.root.destroy()\n    \n    def ejecutar(self):\n        self.root.protocol(\"WM_DELETE_WINDOW\", self.on_closing)\n        self.root.mainloop()\n\nif __name__ == \"__main__\":\n    app = ReproductorAudioAvanzado()\n    app.ejecutar()