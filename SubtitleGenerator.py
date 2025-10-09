"""
Sistema de Generación Automática de Subtítulos
Genera subtítulos automáticamente con traducción y sincronización inteligente
"""

import os
import json
import time
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import numpy as np
import librosa
import torch
from transformers import WhisperProcessor, WhisperForConditionalGeneration
import speech_recognition as sr
from pydub import AudioSegment
from pydub.silence import split_on_silence
import re
from datetime import datetime, timedelta
import sqlite3
from googletrans import Translator
import deepl
import openai


class SubtitleGenerator:
    def __init__(self, master=None):
        self.master = master or tk.Tk()
        self.config = self.load_config()
        self.current_audio = None
        self.current_segments = []
        self.subtitles = []
        self.models_loaded = False
        self.db_path = "subtitles.db"

        self.setup_database()
        self.setup_ui()
        self.load_models_async()

    def load_config(self):
        config_file = "subtitle_config.json"
        default_config = {
            "whisper_model": "openai/whisper-base",
            "target_language": "es",
            "max_segment_length": 5.0,
            "min_segment_length": 0.5,
            "silence_threshold": -40,
            "use_vad": True,
            "translation_service": "google",
            "google_translate_key": "",
            "deepl_key": "",
            "openai_key": "",
            "subtitle_format": "srt",
            "max_chars_per_line": 80,
            "max_lines_per_subtitle": 2,
            "auto_sync": True,
            "speaker_detection": False,
            "confidence_threshold": 0.7,
            "output_directory": "subtitles"
        }

        try:
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                return config
            else:
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(default_config, f, indent=4, ensure_ascii=False)
                return default_config
        except Exception as e:
            print(f"Error cargando configuración: {e}")
            return default_config

    def save_config(self):
        try:
            with open("subtitle_config.json", 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando configuración: {e}")

    def setup_database(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS subtitle_projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_name TEXT NOT NULL,
                    audio_file_path TEXT NOT NULL,
                    creation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    source_language TEXT,
                    target_language TEXT,
                    total_segments INTEGER,
                    status TEXT DEFAULT 'in_progress'
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS subtitle_segments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_id INTEGER,
                    segment_index INTEGER,
                    start_time REAL,
                    end_time REAL,
                    original_text TEXT,
                    translated_text TEXT,
                    confidence_score REAL,
                    speaker_id TEXT,
                    is_manual_edit BOOLEAN DEFAULT FALSE,
                    FOREIGN KEY (project_id) REFERENCES subtitle_projects (id)
                )
            ''')

            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error configurando base de datos: {e}")

    def setup_ui(self):
        self.master.title("Generador Automático de Subtítulos")
        self.master.geometry("1200x900")

        # Notebook principal
        self.notebook = ttk.Notebook(self.master)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Pestaña de generación
        self.generation_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.generation_frame, text="Generar")
        self.setup_generation_tab()

        # Pestaña de edición
        self.editing_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.editing_frame, text="Editar")
        self.setup_editing_tab()

        # Pestaña de proyectos
        self.projects_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.projects_frame, text="Proyectos")
        self.setup_projects_tab()

        # Pestaña de configuración
        self.config_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.config_frame, text="Configuración")
        self.setup_config_tab()

    def setup_generation_tab(self):
        # Selección de archivo
        file_frame = ttk.LabelFrame(self.generation_frame, text="Archivo de audio")
        file_frame.pack(fill=tk.X, padx=10, pady=5)

        file_select_frame = ttk.Frame(file_frame)
        file_select_frame.pack(fill=tk.X, padx=5, pady=5)

        self.audio_file_var = tk.StringVar()
        file_entry = tk.Entry(file_select_frame, textvariable=self.audio_file_var, width=60)
        file_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        browse_btn = ttk.Button(file_select_frame, text="Explorar", command=self.browse_audio_file)
        browse_btn.pack(side=tk.RIGHT, padx=5)

        # Configuración de proyecto
        project_frame = ttk.LabelFrame(self.generation_frame, text="Configuración del proyecto")
        project_frame.pack(fill=tk.X, padx=10, pady=5)

        project_config_frame = ttk.Frame(project_frame)
        project_config_frame.pack(fill=tk.X, padx=5, pady=5)

        # Fila 1
        row1 = ttk.Frame(project_config_frame)
        row1.pack(fill=tk.X, pady=2)

        ttk.Label(row1, text="Nombre del proyecto:").pack(side=tk.LEFT)
        self.project_name_var = tk.StringVar()
        project_entry = tk.Entry(row1, textvariable=self.project_name_var, width=30)
        project_entry.pack(side=tk.LEFT, padx=5)

        ttk.Label(row1, text="Idioma origen:").pack(side=tk.LEFT, padx=(20,5))
        self.source_lang_var = tk.StringVar(value="auto")
        source_combo = ttk.Combobox(row1, textvariable=self.source_lang_var,
                                   values=["auto", "es", "en", "fr", "de", "it", "pt"], width=10)
        source_combo.pack(side=tk.LEFT, padx=5)

        # Fila 2
        row2 = ttk.Frame(project_config_frame)
        row2.pack(fill=tk.X, pady=2)

        ttk.Label(row2, text="Idioma destino:").pack(side=tk.LEFT)
        self.target_lang_var = tk.StringVar(value="es")
        target_combo = ttk.Combobox(row2, textvariable=self.target_lang_var,
                                   values=["es", "en", "fr", "de", "it", "pt", "zh", "ja"], width=10)
        target_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(row2, text="Formato:").pack(side=tk.LEFT, padx=(20,5))
        self.format_var = tk.StringVar(value="srt")
        format_combo = ttk.Combobox(row2, textvariable=self.format_var,
                                   values=["srt", "vtt", "ass", "txt"], width=10)
        format_combo.pack(side=tk.LEFT, padx=5)

        # Opciones avanzadas
        options_frame = ttk.LabelFrame(self.generation_frame, text="Opciones de generación")
        options_frame.pack(fill=tk.X, padx=10, pady=5)

        options_grid = ttk.Frame(options_frame)
        options_grid.pack(fill=tk.X, padx=5, pady=5)

        # Columna 1
        col1 = ttk.Frame(options_grid)
        col1.pack(side=tk.LEFT, fill=tk.Y, padx=10)

        self.auto_sync_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col1, text="Sincronización automática", variable=self.auto_sync_var).pack(anchor=tk.W)

        self.use_vad_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col1, text="Detección de actividad vocal", variable=self.use_vad_var).pack(anchor=tk.W)

        self.speaker_detection_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(col1, text="Detección de hablantes", variable=self.speaker_detection_var).pack(anchor=tk.W)

        # Columna 2
        col2 = ttk.Frame(options_grid)
        col2.pack(side=tk.LEFT, fill=tk.Y, padx=10)

        self.translate_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col2, text="Traducir automáticamente", variable=self.translate_var).pack(anchor=tk.W)

        self.quality_check_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col2, text="Control de calidad", variable=self.quality_check_var).pack(anchor=tk.W)

        self.timing_optimization_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col2, text="Optimización de tiempos", variable=self.timing_optimization_var).pack(anchor=tk.W)

        # Parámetros de segmentación
        segment_frame = ttk.LabelFrame(self.generation_frame, text="Parámetros de segmentación")
        segment_frame.pack(fill=tk.X, padx=10, pady=5)

        segment_config = ttk.Frame(segment_frame)
        segment_config.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(segment_config, text="Duración máxima (s):").pack(side=tk.LEFT)
        self.max_duration_var = tk.DoubleVar(value=5.0)
        max_duration_spin = ttk.Spinbox(segment_config, from_=1.0, to=10.0, increment=0.5,
                                       textvariable=self.max_duration_var, width=10)
        max_duration_spin.pack(side=tk.LEFT, padx=5)

        ttk.Label(segment_config, text="Umbral de silencio (dB):").pack(side=tk.LEFT, padx=(20,5))
        self.silence_threshold_var = tk.IntVar(value=-40)
        silence_spin = ttk.Spinbox(segment_config, from_=-60, to=-20, increment=5,
                                  textvariable=self.silence_threshold_var, width=10)
        silence_spin.pack(side=tk.LEFT, padx=5)

        ttk.Label(segment_config, text="Máx. caracteres/línea:").pack(side=tk.LEFT, padx=(20,5))
        self.max_chars_var = tk.IntVar(value=80)
        chars_spin = ttk.Spinbox(segment_config, from_=40, to=120, increment=10,
                                textvariable=self.max_chars_var, width=10)
        chars_spin.pack(side=tk.LEFT, padx=5)

        # Botones de acción
        action_frame = ttk.Frame(self.generation_frame)
        action_frame.pack(fill=tk.X, padx=10, pady=10)

        generate_btn = ttk.Button(action_frame, text="Generar Subtítulos", command=self.generate_subtitles)
        generate_btn.pack(side=tk.LEFT, padx=5)

        preview_btn = ttk.Button(action_frame, text="Vista Previa", command=self.preview_audio)
        preview_btn.pack(side=tk.LEFT, padx=5)

        stop_btn = ttk.Button(action_frame, text="Detener", command=self.stop_generation)
        stop_btn.pack(side=tk.LEFT, padx=5)

        # Estado y progreso
        status_frame = ttk.LabelFrame(self.generation_frame, text="Progreso de generación")
        status_frame.pack(fill=tk.X, padx=10, pady=5)

        self.status_label = ttk.Label(status_frame, text="Listo para generar")
        self.status_label.pack(side=tk.LEFT, padx=5, pady=5)

        self.progress = ttk.Progressbar(status_frame, mode='determinate')
        self.progress.pack(side=tk.RIGHT, padx=5, pady=5, fill=tk.X, expand=True)

        # Log de progreso
        log_frame = ttk.LabelFrame(self.generation_frame, text="Log de generación")
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.log_text = tk.Text(log_frame, height=10)
        log_scroll = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scroll.set)

        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def setup_editing_tab(self):
        # Panel superior - controles de reproducción y vista previa
        control_frame = ttk.LabelFrame(self.editing_frame, text="Controles de reproducción")
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        playback_frame = ttk.Frame(control_frame)
        playback_frame.pack(fill=tk.X, padx=5, pady=5)

        # Controles de reproducción
        play_btn = ttk.Button(playback_frame, text="▶", command=self.play_audio)
        play_btn.pack(side=tk.LEFT, padx=2)

        pause_btn = ttk.Button(playback_frame, text="⏸", command=self.pause_audio)
        pause_btn.pack(side=tk.LEFT, padx=2)

        stop_play_btn = ttk.Button(playback_frame, text="⏹", command=self.stop_audio)
        stop_play_btn.pack(side=tk.LEFT, padx=2)

        # Posición de reproducción
        ttk.Label(playback_frame, text="Posición:").pack(side=tk.LEFT, padx=(20,5))
        self.position_var = tk.StringVar(value="00:00")
        ttk.Label(playback_frame, textvariable=self.position_var).pack(side=tk.LEFT)

        # Zoom de línea de tiempo
        ttk.Label(playback_frame, text="Zoom:").pack(side=tk.LEFT, padx=(20,5))
        self.zoom_var = tk.DoubleVar(value=1.0)
        zoom_scale = ttk.Scale(playback_frame, from_=0.1, to=5.0, variable=self.zoom_var,
                              orient=tk.HORIZONTAL, length=100)
        zoom_scale.pack(side=tk.LEFT, padx=5)

        # Panel principal - lista de subtítulos editables
        main_frame = ttk.Frame(self.editing_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Lista de subtítulos
        subtitle_frame = ttk.LabelFrame(main_frame, text="Subtítulos")
        subtitle_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,5))

        # Treeview para subtítulos
        columns = ("Inicio", "Fin", "Duración", "Texto Original", "Traducción")
        self.subtitle_tree = ttk.Treeview(subtitle_frame, columns=columns, show="headings", height=20)

        for col in columns:
            self.subtitle_tree.heading(col, text=col)
            self.subtitle_tree.column(col, width=150)

        subtitle_scroll = ttk.Scrollbar(subtitle_frame, orient=tk.VERTICAL, command=self.subtitle_tree.yview)
        self.subtitle_tree.configure(yscrollcommand=subtitle_scroll.set)

        self.subtitle_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        subtitle_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        self.subtitle_tree.bind('<<TreeviewSelect>>', self.on_subtitle_select)
        self.subtitle_tree.bind('<Double-1>', self.edit_subtitle)

        # Panel de edición
        edit_panel = ttk.LabelFrame(main_frame, text="Editor de subtítulo")
        edit_panel.pack(side=tk.RIGHT, fill=tk.Y, width=400, padx=(5,0))

        # Tiempos
        time_frame = ttk.Frame(edit_panel)
        time_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(time_frame, text="Inicio:").pack(side=tk.LEFT)
        self.start_time_var = tk.StringVar()
        start_entry = tk.Entry(time_frame, textvariable=self.start_time_var, width=10)
        start_entry.pack(side=tk.LEFT, padx=5)

        ttk.Label(time_frame, text="Fin:").pack(side=tk.LEFT, padx=(10,5))
        self.end_time_var = tk.StringVar()
        end_entry = tk.Entry(time_frame, textvariable=self.end_time_var, width=10)
        end_entry.pack(side=tk.LEFT, padx=5)

        # Texto original
        ttk.Label(edit_panel, text="Texto original:").pack(anchor=tk.W, padx=5, pady=(10,2))
        self.original_text = tk.Text(edit_panel, height=4, wrap=tk.WORD)
        self.original_text.pack(fill=tk.X, padx=5, pady=2)

        # Traducción
        ttk.Label(edit_panel, text="Traducción:").pack(anchor=tk.W, padx=5, pady=(10,2))
        self.translated_text = tk.Text(edit_panel, height=4, wrap=tk.WORD)
        self.translated_text.pack(fill=tk.X, padx=5, pady=2)

        # Botones de edición
        edit_buttons = ttk.Frame(edit_panel)
        edit_buttons.pack(fill=tk.X, padx=5, pady=10)

        save_edit_btn = ttk.Button(edit_buttons, text="Guardar", command=self.save_subtitle_edit)
        save_edit_btn.pack(side=tk.LEFT, padx=2)

        cancel_edit_btn = ttk.Button(edit_buttons, text="Cancelar", command=self.cancel_subtitle_edit)
        cancel_edit_btn.pack(side=tk.LEFT, padx=2)

        retranslate_btn = ttk.Button(edit_buttons, text="Re-traducir", command=self.retranslate_subtitle)
        retranslate_btn.pack(side=tk.LEFT, padx=2)

        # Herramientas adicionales
        tools_frame = ttk.LabelFrame(edit_panel, text="Herramientas")
        tools_frame.pack(fill=tk.X, padx=5, pady=10)

        merge_btn = ttk.Button(tools_frame, text="Unir con siguiente", command=self.merge_subtitles)
        merge_btn.pack(fill=tk.X, padx=5, pady=2)

        split_btn = ttk.Button(tools_frame, text="Dividir subtítulo", command=self.split_subtitle)
        split_btn.pack(fill=tk.X, padx=5, pady=2)

        adjust_timing_btn = ttk.Button(tools_frame, text="Ajustar tiempos", command=self.adjust_timing)
        adjust_timing_btn.pack(fill=tk.X, padx=5, pady=2)

    def setup_projects_tab(self):
        # Lista de proyectos
        projects_list_frame = ttk.LabelFrame(self.projects_frame, text="Proyectos guardados")
        projects_list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Treeview para proyectos
        proj_columns = ("Nombre", "Fecha", "Idiomas", "Segmentos", "Estado")
        self.projects_tree = ttk.Treeview(projects_list_frame, columns=proj_columns, show="headings")

        for col in proj_columns:
            self.projects_tree.heading(col, text=col)
            self.projects_tree.column(col, width=120)

        projects_scroll = ttk.Scrollbar(projects_list_frame, orient=tk.VERTICAL, command=self.projects_tree.yview)
        self.projects_tree.configure(yscrollcommand=projects_scroll.set)

        self.projects_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        projects_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        self.projects_tree.bind('<<TreeviewSelect>>', self.on_project_select)

        # Panel de acciones
        actions_frame = ttk.LabelFrame(self.projects_frame, text="Acciones del proyecto")
        actions_frame.pack(side=tk.RIGHT, fill=tk.Y, width=300, padx=5, pady=5)

        # Información del proyecto seleccionado
        info_frame = ttk.LabelFrame(actions_frame, text="Información")
        info_frame.pack(fill=tk.X, padx=5, pady=5)

        self.project_info_text = tk.Text(info_frame, height=8, state=tk.DISABLED)
        self.project_info_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Botones de acción
        buttons_frame = ttk.Frame(actions_frame)
        buttons_frame.pack(fill=tk.X, padx=5, pady=10)

        load_btn = ttk.Button(buttons_frame, text="Cargar Proyecto", command=self.load_project)
        load_btn.pack(fill=tk.X, pady=2)

        export_btn = ttk.Button(buttons_frame, text="Exportar Subtítulos", command=self.export_subtitles)
        export_btn.pack(fill=tk.X, pady=2)

        duplicate_btn = ttk.Button(buttons_frame, text="Duplicar Proyecto", command=self.duplicate_project)
        duplicate_btn.pack(fill=tk.X, pady=2)

        delete_btn = ttk.Button(buttons_frame, text="Eliminar Proyecto", command=self.delete_project)
        delete_btn.pack(fill=tk.X, pady=2)

        refresh_btn = ttk.Button(buttons_frame, text="Actualizar Lista", command=self.refresh_projects)
        refresh_btn.pack(fill=tk.X, pady=2)

    def setup_config_tab(self):
        # Configuración de modelos
        models_frame = ttk.LabelFrame(self.config_frame, text="Configuración de modelos")
        models_frame.pack(fill=tk.X, padx=10, pady=5)

        whisper_frame = ttk.Frame(models_frame)
        whisper_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(whisper_frame, text="Modelo Whisper:").pack(side=tk.LEFT)
        self.whisper_model_var = tk.StringVar(value=self.config.get("whisper_model"))
        whisper_combo = ttk.Combobox(whisper_frame, textvariable=self.whisper_model_var,
                                    values=["openai/whisper-tiny", "openai/whisper-base",
                                           "openai/whisper-small", "openai/whisper-medium"], width=30)
        whisper_combo.pack(side=tk.LEFT, padx=5)

        # Configuración de traducción
        translation_frame = ttk.LabelFrame(self.config_frame, text="Servicios de traducción")
        translation_frame.pack(fill=tk.X, padx=10, pady=5)

        service_frame = ttk.Frame(translation_frame)
        service_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(service_frame, text="Servicio principal:").pack(side=tk.LEFT)
        self.translation_service_var = tk.StringVar(value=self.config.get("translation_service"))
        service_combo = ttk.Combobox(service_frame, textvariable=self.translation_service_var,
                                    values=["google", "deepl", "openai"], width=15)
        service_combo.pack(side=tk.LEFT, padx=5)

        # APIs
        apis_frame = ttk.LabelFrame(self.config_frame, text="Claves de API")
        apis_frame.pack(fill=tk.X, padx=10, pady=5)

        # Google Translate
        google_frame = ttk.Frame(apis_frame)
        google_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(google_frame, text="Google Translate:").pack(side=tk.LEFT)
        self.google_key_var = tk.StringVar(value=self.config.get("google_translate_key"))
        google_entry = tk.Entry(google_frame, textvariable=self.google_key_var, width=50, show="*")
        google_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        # DeepL
        deepl_frame = ttk.Frame(apis_frame)
        deepl_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(deepl_frame, text="DeepL API:").pack(side=tk.LEFT)
        self.deepl_key_var = tk.StringVar(value=self.config.get("deepl_key"))
        deepl_entry = tk.Entry(deepl_frame, textvariable=self.deepl_key_var, width=50, show="*")
        deepl_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        # OpenAI
        openai_frame = ttk.Frame(apis_frame)
        openai_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(openai_frame, text="OpenAI API:").pack(side=tk.LEFT)
        self.openai_key_var = tk.StringVar(value=self.config.get("openai_key"))
        openai_entry = tk.Entry(openai_frame, textvariable=self.openai_key_var, width=50, show="*")
        openai_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        # Configuración de salida
        output_frame = ttk.LabelFrame(self.config_frame, text="Configuración de salida")
        output_frame.pack(fill=tk.X, padx=10, pady=5)

        output_dir_frame = ttk.Frame(output_frame)
        output_dir_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(output_dir_frame, text="Directorio de salida:").pack(side=tk.LEFT)
        self.output_dir_var = tk.StringVar(value=self.config.get("output_directory"))
        output_entry = tk.Entry(output_dir_frame, textvariable=self.output_dir_var, width=40)
        output_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        browse_output_btn = ttk.Button(output_dir_frame, text="Explorar", command=self.browse_output_dir)
        browse_output_btn.pack(side=tk.RIGHT, padx=5)

        # Botones de configuración
        config_buttons = ttk.Frame(self.config_frame)
        config_buttons.pack(fill=tk.X, padx=10, pady=10)

        save_config_btn = ttk.Button(config_buttons, text="Guardar configuración", command=self.save_configuration)
        save_config_btn.pack(side=tk.LEFT, padx=5)

        test_apis_btn = ttk.Button(config_buttons, text="Probar APIs", command=self.test_apis)
        test_apis_btn.pack(side=tk.LEFT, padx=5)

        reset_config_btn = ttk.Button(config_buttons, text="Restablecer", command=self.reset_configuration)
        reset_config_btn.pack(side=tk.LEFT, padx=5)

    def load_models_async(self):
        """Carga los modelos en un hilo separado"""
        loading_thread = threading.Thread(target=self.load_models)
        loading_thread.daemon = True
        loading_thread.start()

    def load_models(self):
        try:
            self.log_message("Cargando modelos de transcripción...")
            self.update_status("Cargando modelos...")

            # Cargar Whisper
            self.whisper_processor = WhisperProcessor.from_pretrained(self.config.get("whisper_model"))
            self.whisper_model = WhisperForConditionalGeneration.from_pretrained(self.config.get("whisper_model"))

            # Configurar servicios de traducción
            self.translator = Translator()

            if self.config.get("deepl_key"):
                self.deepl_translator = deepl.Translator(self.config["deepl_key"])

            if self.config.get("openai_key"):
                openai.api_key = self.config["openai_key"]

            self.models_loaded = True
            self.log_message("Modelos cargados exitosamente")
            self.update_status("Listo para generar subtítulos")

        except Exception as e:
            self.log_message(f"Error cargando modelos: {str(e)}")
            self.update_status("Error cargando modelos")

    def browse_audio_file(self):
        filename = filedialog.askopenfilename(
            filetypes=[
                ("Audio files", "*.mp3 *.wav *.flac *.aac *.ogg *.m4a"),
                ("Video files", "*.mp4 *.avi *.mov *.mkv"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.audio_file_var.set(filename)
            if not self.project_name_var.get():
                base_name = os.path.splitext(os.path.basename(filename))[0]
                self.project_name_var.set(f"Subtítulos_{base_name}")

    def generate_subtitles(self):
        audio_file = self.audio_file_var.get()
        project_name = self.project_name_var.get()

        if not audio_file or not os.path.exists(audio_file):
            messagebox.showwarning("Advertencia", "Seleccione un archivo de audio válido")
            return

        if not project_name:
            messagebox.showwarning("Advertencia", "Ingrese un nombre para el proyecto")
            return

        if not self.models_loaded:
            messagebox.showwarning("Advertencia", "Los modelos aún se están cargando")
            return

        # Iniciar generación en hilo separado
        self.generation_thread = threading.Thread(
            target=self.perform_subtitle_generation,
            args=(audio_file, project_name)
        )
        self.generation_thread.daemon = True
        self.generation_thread.start()

    def perform_subtitle_generation(self, audio_file, project_name):
        try:
            self.update_status("Iniciando generación...")
            self.progress['value'] = 0

            # 1. Crear proyecto en base de datos
            project_id = self.create_project(audio_file, project_name)
            self.log_message(f"Proyecto creado: {project_name}")

            # 2. Cargar y procesar audio
            self.update_status("Cargando audio...")
            self.progress['value'] = 10
            audio_data = self.load_audio(audio_file)

            # 3. Segmentar audio
            self.update_status("Segmentando audio...")
            self.progress['value'] = 20
            segments = self.segment_audio(audio_data)
            self.log_message(f"Audio segmentado en {len(segments)} partes")

            # 4. Transcribir cada segmento
            self.update_status("Transcribiendo audio...")
            total_segments = len(segments)

            for i, segment in enumerate(segments):
                if hasattr(self, '_stop_generation') and self._stop_generation:
                    break

                progress_value = 20 + (i / total_segments) * 60
                self.progress['value'] = progress_value

                transcription = self.transcribe_segment(segment)
                self.log_message(f"Segmento {i+1}/{total_segments} transcrito")

                # Guardar segmento en BD
                self.save_segment(project_id, i, segment, transcription)

            # 5. Traducir si es necesario
            if self.translate_var.get():
                self.update_status("Traduciendo subtítulos...")
                self.progress['value'] = 80
                self.translate_project(project_id)

            # 6. Optimizar tiempos si está habilitado
            if self.timing_optimization_var.get():
                self.update_status("Optimizando tiempos...")
                self.progress['value'] = 90
                self.optimize_timing(project_id)

            # 7. Control de calidad
            if self.quality_check_var.get():
                self.update_status("Control de calidad...")
                self.quality_check_project(project_id)

            self.progress['value'] = 100
            self.update_status("Generación completada")
            self.log_message("Subtítulos generados exitosamente")

            # Cargar subtítulos en la pestaña de edición
            self.load_project_for_editing(project_id)
            self.refresh_projects()

        except Exception as e:
            self.log_message(f"Error durante la generación: {str(e)}")
            self.update_status("Error en generación")

    def load_audio(self, file_path):
        """Carga el archivo de audio"""
        try:
            if file_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                # Extraer audio de video
                audio = AudioSegment.from_file(file_path)
            else:
                audio = AudioSegment.from_file(file_path)

            # Convertir a mono y 16kHz para Whisper
            audio = audio.set_channels(1).set_frame_rate(16000)
            return audio

        except Exception as e:
            raise Exception(f"Error cargando audio: {str(e)}")

    def segment_audio(self, audio_data):
        """Segmenta el audio en partes manejables"""
        try:
            segments = []

            if self.use_vad_var.get():
                # Usar detección de actividad vocal
                segments = self.segment_with_vad(audio_data)
            else:
                # Segmentación por silencio
                segments = self.segment_by_silence(audio_data)

            return segments

        except Exception as e:
            raise Exception(f"Error segmentando audio: {str(e)}")

    def segment_with_vad(self, audio_data):
        """Segmenta usando detección de actividad vocal"""
        try:
            # Convertir a numpy array
            samples = np.array(audio_data.get_array_of_samples(), dtype=np.float32)

            if audio_data.channels == 2:
                samples = samples.reshape((-1, 2))
                samples = samples.mean(axis=1)

            # Normalizar
            samples = samples / np.max(np.abs(samples))

            # Parámetros de VAD
            frame_duration = 0.025  # 25ms
            frame_size = int(audio_data.frame_rate * frame_duration)
            hop_size = frame_size // 2

            # Calcular energía por frame
            energy = []
            for i in range(0, len(samples) - frame_size, hop_size):
                frame = samples[i:i + frame_size]
                frame_energy = np.sum(frame ** 2)
                energy.append(frame_energy)

            energy = np.array(energy)

            # Umbral adaptativo
            threshold = np.mean(energy) * 0.1

            # Encontrar segmentos de voz
            voice_frames = energy > threshold
            segments = []

            start_frame = None
            for i, is_voice in enumerate(voice_frames):
                time_s = i * hop_size / audio_data.frame_rate

                if is_voice and start_frame is None:
                    start_frame = i
                elif not is_voice and start_frame is not None:
                    start_time = start_frame * hop_size / audio_data.frame_rate
                    end_time = time_s

                    if end_time - start_time >= self.config.get("min_segment_length", 0.5):
                        start_ms = int(start_time * 1000)
                        end_ms = int(end_time * 1000)
                        segment_audio = audio_data[start_ms:end_ms]

                        segments.append({
                            'audio': segment_audio,
                            'start_time': start_time,
                            'end_time': end_time,
                            'duration': end_time - start_time
                        })

                    start_frame = None

            return segments

        except Exception as e:
            self.log_message(f"Error en VAD: {str(e)}")
            return self.segment_by_silence(audio_data)

    def segment_by_silence(self, audio_data):
        """Segmenta el audio por detección de silencios"""
        try:
            silence_thresh = self.silence_threshold_var.get()
            max_duration_ms = int(self.max_duration_var.get() * 1000)

            # Detectar silencios
            chunks = split_on_silence(
                audio_data,
                min_silence_len=500,  # 500ms de silencio mínimo
                silence_thresh=silence_thresh,
                keep_silence=100  # Mantener 100ms de silencio
            )

            segments = []
            current_time = 0

            for chunk in chunks:
                duration_ms = len(chunk)

                # Dividir chunks largos
                if duration_ms > max_duration_ms:
                    sub_chunks = self.split_long_chunk(chunk, max_duration_ms)
                    for sub_chunk in sub_chunks:
                        sub_duration = len(sub_chunk) / 1000.0
                        segments.append({
                            'audio': sub_chunk,
                            'start_time': current_time,
                            'end_time': current_time + sub_duration,
                            'duration': sub_duration
                        })
                        current_time += sub_duration
                else:
                    duration_s = duration_ms / 1000.0
                    segments.append({
                        'audio': chunk,
                        'start_time': current_time,
                        'end_time': current_time + duration_s,
                        'duration': duration_s
                    })
                    current_time += duration_s

            return segments

        except Exception as e:
            raise Exception(f"Error segmentando por silencio: {str(e)}")

    def split_long_chunk(self, chunk, max_duration_ms):
        """Divide chunks largos en partes más pequeñas"""
        sub_chunks = []
        start = 0

        while start < len(chunk):
            end = min(start + max_duration_ms, len(chunk))
            sub_chunk = chunk[start:end]
            sub_chunks.append(sub_chunk)
            start = end

        return sub_chunks

    def transcribe_segment(self, segment):
        """Transcribe un segmento de audio individual"""
        try:
            # Convertir AudioSegment a numpy array
            samples = np.array(segment['audio'].get_array_of_samples(), dtype=np.float32)

            if segment['audio'].channels == 2:
                samples = samples.reshape((-1, 2))
                samples = samples.mean(axis=1)

            # Normalizar
            samples = samples / np.max(np.abs(samples)) if np.max(np.abs(samples)) > 0 else samples

            # Procesar con Whisper
            inputs = self.whisper_processor(
                samples,
                sampling_rate=16000,
                return_tensors="pt"
            )

            with torch.no_grad():
                predicted_ids = self.whisper_model.generate(
                    inputs["input_features"],
                    max_length=448,
                    num_beams=5,
                    length_penalty=1.0
                )

            transcription = self.whisper_processor.batch_decode(
                predicted_ids, skip_special_tokens=True
            )[0]

            # Limpiar transcripción
            transcription = self.clean_transcription(transcription)

            return {
                'text': transcription,
                'confidence': 0.8,  # Placeholder - Whisper no devuelve confianza directa
                'language': self.source_lang_var.get()
            }

        except Exception as e:
            self.log_message(f"Error transcribiendo segmento: {str(e)}")
            return {'text': '', 'confidence': 0.0, 'language': 'unknown'}

    def clean_transcription(self, text):
        """Limpia y formatea la transcripción"""
        # Remover espacios extras
        text = re.sub(r'\s+', ' ', text).strip()

        # Capitalizar primera letra
        if text:
            text = text[0].upper() + text[1:]

        # Asegurar puntuación final
        if text and text[-1] not in '.!?':
            text += '.'

        return text

    def translate_text(self, text, target_lang):
        """Traduce un texto al idioma objetivo"""
        try:
            service = self.translation_service_var.get()

            if service == "google":
                result = self.translator.translate(text, dest=target_lang)
                return result.text

            elif service == "deepl" and hasattr(self, 'deepl_translator'):
                result = self.deepl_translator.translate_text(text, target_lang=target_lang.upper())
                return result.text

            elif service == "openai" and self.config.get("openai_key"):
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{
                        "role": "user",
                        "content": f"Translate the following text to {target_lang}: {text}"
                    }],
                    max_tokens=200,
                    temperature=0.3
                )
                return response.choices[0].message.content

            else:
                # Fallback a Google Translate sin API
                result = self.translator.translate(text, dest=target_lang)
                return result.text

        except Exception as e:
            self.log_message(f"Error traduciendo: {str(e)}")
            return text

    def create_project(self, audio_file, project_name):
        """Crea un nuevo proyecto en la base de datos"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO subtitle_projects (
                    project_name, audio_file_path, source_language, target_language
                ) VALUES (?, ?, ?, ?)
            ''', (
                project_name,
                audio_file,
                self.source_lang_var.get(),
                self.target_lang_var.get()
            ))

            project_id = cursor.lastrowid
            conn.commit()
            conn.close()

            return project_id

        except Exception as e:
            raise Exception(f"Error creando proyecto: {str(e)}")

    def save_segment(self, project_id, index, segment, transcription):
        """Guarda un segmento transcrito en la base de datos"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO subtitle_segments (
                    project_id, segment_index, start_time, end_time,
                    original_text, confidence_score
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                project_id,
                index,
                segment['start_time'],
                segment['end_time'],
                transcription['text'],
                transcription['confidence']
            ))

            conn.commit()
            conn.close()

        except Exception as e:
            self.log_message(f"Error guardando segmento: {str(e)}")

    def translate_project(self, project_id):
        """Traduce todos los segmentos de un proyecto"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT id, original_text FROM subtitle_segments
                WHERE project_id = ? AND original_text != ""
            ''', (project_id,))

            segments = cursor.fetchall()
            target_lang = self.target_lang_var.get()

            for segment_id, original_text in segments:
                translated_text = self.translate_text(original_text, target_lang)

                cursor.execute('''
                    UPDATE subtitle_segments
                    SET translated_text = ?
                    WHERE id = ?
                ''', (translated_text, segment_id))

            conn.commit()
            conn.close()

        except Exception as e:
            self.log_message(f"Error traduciendo proyecto: {str(e)}")

    def optimize_timing(self, project_id):
        """Optimiza los tiempos de los subtítulos"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT id, start_time, end_time, original_text
                FROM subtitle_segments
                WHERE project_id = ?
                ORDER BY segment_index
            ''', (project_id,))

            segments = cursor.fetchall()

            for i, (seg_id, start_time, end_time, text) in enumerate(segments):
                # Calcular duración óptima basada en longitud del texto
                text_length = len(text) if text else 0
                reading_speed = 15  # caracteres por segundo
                min_duration = max(1.0, text_length / reading_speed)

                current_duration = end_time - start_time

                # Ajustar si es necesario
                if current_duration < min_duration:
                    # Extender duración
                    new_end_time = start_time + min_duration

                    # Verificar conflicto con siguiente segmento
                    if i < len(segments) - 1:
                        next_start = segments[i + 1][1]
                        if new_end_time > next_start:
                            new_end_time = next_start - 0.1

                    cursor.execute('''
                        UPDATE subtitle_segments
                        SET end_time = ?
                        WHERE id = ?
                    ''', (new_end_time, seg_id))

            conn.commit()
            conn.close()

        except Exception as e:
            self.log_message(f"Error optimizando tiempos: {str(e)}")

    def quality_check_project(self, project_id):
        """Realiza control de calidad en los subtítulos"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT id, original_text, translated_text, start_time, end_time
                FROM subtitle_segments
                WHERE project_id = ?
            ''', (project_id,))

            segments = cursor.fetchall()
            issues = []

            for seg_id, original, translated, start_time, end_time in segments:
                # Verificar duración mínima/máxima
                duration = end_time - start_time
                if duration < 0.5:
                    issues.append(f"Segmento {seg_id}: Duración muy corta ({duration:.2f}s)")
                elif duration > 10.0:
                    issues.append(f"Segmento {seg_id}: Duración muy larga ({duration:.2f}s)")

                # Verificar longitud del texto
                if translated:
                    if len(translated) > self.max_chars_var.get():
                        issues.append(f"Segmento {seg_id}: Texto muy largo ({len(translated)} chars)")

                # Verificar texto vacío
                if not original and not translated:
                    issues.append(f"Segmento {seg_id}: Sin contenido")

            if issues:
                self.log_message("Problemas detectados en control de calidad:")
                for issue in issues[:10]:  # Mostrar solo los primeros 10
                    self.log_message(f"  - {issue}")

            conn.close()

        except Exception as e:
            self.log_message(f"Error en control de calidad: {str(e)}")

    def log_message(self, message):
        """Agrega un mensaje al log"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"

        self.log_text.insert(tk.END, log_message)
        self.log_text.see(tk.END)
        self.master.update_idletasks()

    def update_status(self, status):
        """Actualiza el estado mostrado"""
        self.status_label.config(text=status)
        self.master.update_idletasks()

    def stop_generation(self):
        """Detiene la generación en curso"""
        self._stop_generation = True
        self.update_status("Deteniendo...")

    def preview_audio(self):
        """Reproduce una vista previa del audio"""
        # Implementar reproducción de audio
        messagebox.showinfo("Vista Previa", "Función de vista previa no implementada")

    def play_audio(self):
        """Reproduce el audio"""
        # Implementar control de reproducción
        pass

    def pause_audio(self):
        """Pausa el audio"""
        pass

    def stop_audio(self):
        """Detiene el audio"""
        pass

    def on_subtitle_select(self, event):
        """Maneja la selección de un subtítulo"""
        pass

    def edit_subtitle(self, event):
        """Inicia la edición de un subtítulo"""
        pass

    def save_subtitle_edit(self):
        """Guarda las modificaciones del subtítulo"""
        pass

    def cancel_subtitle_edit(self):
        """Cancela la edición"""
        pass

    def retranslate_subtitle(self):
        """Re-traduce el subtítulo seleccionado"""
        pass

    def merge_subtitles(self):
        """Une dos subtítulos consecutivos"""
        pass

    def split_subtitle(self):
        """Divide un subtítulo en dos"""
        pass

    def adjust_timing(self):
        """Ajusta los tiempos de sincronización"""
        pass

    def load_project_for_editing(self, project_id):
        """Carga un proyecto en la pestaña de edición"""
        try:
            # Limpiar lista actual
            for item in self.subtitle_tree.get_children():
                self.subtitle_tree.delete(item)

            # Cargar segmentos del proyecto
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT start_time, end_time, original_text, translated_text, confidence_score
                FROM subtitle_segments
                WHERE project_id = ?
                ORDER BY segment_index
            ''', (project_id,))

            segments = cursor.fetchall()

            for segment in segments:
                start_time, end_time, original, translated, confidence = segment
                duration = end_time - start_time

                start_str = self.seconds_to_timecode(start_time)
                end_str = self.seconds_to_timecode(end_time)
                duration_str = f"{duration:.2f}s"

                self.subtitle_tree.insert("", tk.END, values=(
                    start_str, end_str, duration_str,
                    original[:50] + "..." if len(original) > 50 else original,
                    translated[:50] + "..." if len(translated) > 50 else translated
                ))

            conn.close()

            # Cambiar a pestaña de edición
            self.notebook.select(1)

        except Exception as e:
            self.log_message(f"Error cargando proyecto para edición: {str(e)}")

    def seconds_to_timecode(self, seconds):
        """Convierte segundos a formato de timecode"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)

        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millisecs:03d}"

    def on_project_select(self, event):
        """Maneja la selección de un proyecto"""
        pass

    def load_project(self):
        """Carga el proyecto seleccionado"""
        pass

    def export_subtitles(self):
        """Exporta los subtítulos del proyecto seleccionado"""
        selection = self.projects_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un proyecto")
            return

        # Obtener formato de exportación
        export_formats = ["srt", "vtt", "ass", "txt"]
        format_dialog = tk.Toplevel(self.master)
        format_dialog.title("Formato de exportación")
        format_dialog.geometry("300x150")

        ttk.Label(format_dialog, text="Seleccione el formato:").pack(pady=10)

        format_var = tk.StringVar(value="srt")
        for fmt in export_formats:
            ttk.Radiobutton(format_dialog, text=fmt.upper(), variable=format_var, value=fmt).pack()

        def export_with_format():
            selected_format = format_var.get()
            format_dialog.destroy()
            self.perform_export(selection[0], selected_format)

        ttk.Button(format_dialog, text="Exportar", command=export_with_format).pack(pady=10)

    def perform_export(self, project_item, export_format):
        """Realiza la exportación en el formato especificado"""
        try:
            # Obtener datos del proyecto (implementar según estructura de datos)
            filename = filedialog.asksaveasfilename(
                defaultextension=f".{export_format}",
                filetypes=[(f"{export_format.upper()} files", f"*.{export_format}")]
            )

            if filename:
                if export_format == "srt":
                    self.export_srt(project_item, filename)
                elif export_format == "vtt":
                    self.export_vtt(project_item, filename)
                elif export_format == "ass":
                    self.export_ass(project_item, filename)
                elif export_format == "txt":
                    self.export_txt(project_item, filename)

                messagebox.showinfo("Éxito", f"Subtítulos exportados a {filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Error exportando: {str(e)}")

    def export_srt(self, project_item, filename):
        """Exporta en formato SRT"""
        # Implementar exportación SRT
        pass

    def export_vtt(self, project_item, filename):
        """Exporta en formato VTT"""
        # Implementar exportación VTT
        pass

    def export_ass(self, project_item, filename):
        """Exporta en formato ASS"""
        # Implementar exportación ASS
        pass

    def export_txt(self, project_item, filename):
        """Exporta como texto plano"""
        # Implementar exportación TXT
        pass

    def duplicate_project(self):
        """Duplica el proyecto seleccionado"""
        pass

    def delete_project(self):
        """Elimina el proyecto seleccionado"""
        pass

    def refresh_projects(self):
        """Actualiza la lista de proyectos"""
        try:
            # Limpiar lista actual
            for item in self.projects_tree.get_children():
                self.projects_tree.delete(item)

            # Cargar desde base de datos
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT project_name, creation_date, source_language, target_language,
                       total_segments, status
                FROM subtitle_projects
                ORDER BY last_modified DESC
            ''')

            projects = cursor.fetchall()

            for project in projects:
                name, date, source, target, segments, status = project
                languages = f"{source} → {target}"
                date_str = date[:10] if date else ""

                self.projects_tree.insert("", tk.END, values=(
                    name, date_str, languages, segments or 0, status or "En progreso"
                ))

            conn.close()

        except Exception as e:
            self.log_message(f"Error actualizando proyectos: {str(e)}")

    def browse_output_dir(self):
        """Selecciona directorio de salida"""
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir_var.set(directory)

    def save_configuration(self):
        """Guarda la configuración actual"""
        self.config["whisper_model"] = self.whisper_model_var.get()
        self.config["translation_service"] = self.translation_service_var.get()
        self.config["google_translate_key"] = self.google_key_var.get()
        self.config["deepl_key"] = self.deepl_key_var.get()
        self.config["openai_key"] = self.openai_key_var.get()
        self.config["output_directory"] = self.output_dir_var.get()

        self.save_config()
        messagebox.showinfo("Éxito", "Configuración guardada correctamente")

    def test_apis(self):
        """Prueba las APIs configuradas"""
        messagebox.showinfo("Prueba", "Probando APIs... (función en desarrollo)")

    def reset_configuration(self):
        """Restablece la configuración a valores por defecto"""
        if messagebox.askyesno("Confirmar", "¿Restablecer configuración?"):
            self.config = self.load_config()
            messagebox.showinfo("Éxito", "Configuración restablecida")


def main():
    try:
        root = tk.Tk()
        app = SubtitleGenerator(root)
        root.mainloop()
    except Exception as e:
        print(f"Error iniciando aplicación: {e}")


if __name__ == "__main__":
    main()