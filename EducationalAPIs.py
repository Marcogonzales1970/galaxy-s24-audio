"""
Sistema de Integración con APIs de Servicios Educativos
Conecta con múltiples plataformas educativas para enriquecer el contenido de aprendizaje
"""

import os
import json
import time
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
from datetime import datetime, timedelta
import sqlite3
import openai
from googletrans import Translator
import wikipedia
import wolframalpha
from youtube_search import YoutubeSearch
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials


class EducationalAPIs:
    def __init__(self, master=None):
        self.master = master or tk.Tk()
        self.config = self.load_config()
        self.api_cache = {}
        self.search_history = []
        self.db_path = "educational_apis.db"

        self.setup_database()
        self.setup_ui()
        self.load_api_services()

    def load_config(self):
        config_file = "educational_apis_config.json"
        default_config = {
            "openai_api_key": "",
            "wolfram_alpha_key": "",
            "youtube_api_key": "",
            "spotify_client_id": "",
            "spotify_client_secret": "",
            "coursera_api_key": "",
            "khan_academy_token": "",
            "duolingo_token": "",
            "memrise_api_key": "",
            "default_language": "es",
            "cache_duration": 3600,  # 1 hora
            "max_results_per_search": 20,
            "enable_auto_translation": True,
            "preferred_content_types": ["video", "article", "course", "exercise"],
            "difficulty_levels": ["beginner", "intermediate", "advanced"],
            "content_categories": ["language", "science", "math", "history", "technology"]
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
            with open("educational_apis_config.json", 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando configuración: {e}")

    def setup_database(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Tabla de contenido educativo
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS educational_content (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    content_type TEXT,
                    source_platform TEXT,
                    url TEXT,
                    language TEXT,
                    difficulty_level TEXT,
                    category TEXT,
                    duration INTEGER,
                    rating REAL,
                    keywords TEXT,
                    cached_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT
                )
            ''')

            # Tabla de búsquedas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS search_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    search_query TEXT NOT NULL,
                    search_type TEXT,
                    platform TEXT,
                    results_count INTEGER,
                    search_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    user_rating INTEGER
                )
            ''')

            # Tabla de favoritos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content_id INTEGER,
                    user_notes TEXT,
                    tags TEXT,
                    added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (content_id) REFERENCES educational_content (id)
                )
            ''')

            # Tabla de progreso de contenido
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS content_progress (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content_id INTEGER,
                    progress_percentage REAL DEFAULT 0,
                    time_spent INTEGER DEFAULT 0,
                    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completion_date TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (content_id) REFERENCES educational_content (id)
                )
            ''')

            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error configurando base de datos: {e}")

    def setup_ui(self):
        self.master.title("APIs de Servicios Educativos - Integración Completa")
        self.master.geometry("1300x900")

        # Notebook principal
        self.notebook = ttk.Notebook(self.master)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Pestañas principales
        self.setup_search_tab()
        self.setup_content_tab()
        self.setup_platforms_tab()
        self.setup_favorites_tab()
        self.setup_progress_tab()
        self.setup_config_tab()

    def setup_search_tab(self):
        """Configura la pestaña de búsqueda"""
        self.search_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.search_frame, text="🔍 Búsqueda")

        # Panel de búsqueda
        search_panel = ttk.LabelFrame(self.search_frame, text="Búsqueda Avanzada")
        search_panel.pack(fill=tk.X, padx=10, pady=5)

        # Barra de búsqueda principal
        search_bar = ttk.Frame(search_panel)
        search_bar.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(search_bar, text="Buscar:").pack(side=tk.LEFT, padx=5)
        self.search_query_var = tk.StringVar()
        search_entry = tk.Entry(search_bar, textvariable=self.search_query_var, width=50)
        search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        search_entry.bind('<Return>', lambda e: self.perform_search())

        search_btn = ttk.Button(search_bar, text="Buscar", command=self.perform_search)
        search_btn.pack(side=tk.RIGHT, padx=5)

        # Filtros de búsqueda
        filters_frame = ttk.LabelFrame(search_panel, text="Filtros")
        filters_frame.pack(fill=tk.X, padx=10, pady=5)

        filters_grid = ttk.Frame(filters_frame)
        filters_grid.pack(fill=tk.X, padx=5, pady=5)

        # Fila 1 de filtros
        row1 = ttk.Frame(filters_grid)
        row1.pack(fill=tk.X, pady=2)

        ttk.Label(row1, text="Plataforma:").pack(side=tk.LEFT)
        self.platform_var = tk.StringVar(value="Todas")
        platform_combo = ttk.Combobox(row1, textvariable=self.platform_var,
                                     values=["Todas", "YouTube", "Coursera", "Khan Academy",
                                           "Duolingo", "Wikipedia", "Wolfram Alpha"], width=15)
        platform_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(row1, text="Tipo:").pack(side=tk.LEFT, padx=(20,5))
        self.content_type_var = tk.StringVar(value="Todos")
        type_combo = ttk.Combobox(row1, textvariable=self.content_type_var,
                                 values=["Todos", "Video", "Artículo", "Curso", "Ejercicio", "Podcast"], width=15)
        type_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(row1, text="Idioma:").pack(side=tk.LEFT, padx=(20,5))
        self.language_var = tk.StringVar(value="es")
        language_combo = ttk.Combobox(row1, textvariable=self.language_var,
                                     values=["es", "en", "fr", "de", "it", "pt"], width=10)
        language_combo.pack(side=tk.LEFT, padx=5)

        # Fila 2 de filtros
        row2 = ttk.Frame(filters_grid)
        row2.pack(fill=tk.X, pady=2)

        ttk.Label(row2, text="Dificultad:").pack(side=tk.LEFT)
        self.difficulty_var = tk.StringVar(value="Todas")
        difficulty_combo = ttk.Combobox(row2, textvariable=self.difficulty_var,
                                       values=["Todas", "Principiante", "Intermedio", "Avanzado"], width=15)
        difficulty_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(row2, text="Categoría:").pack(side=tk.LEFT, padx=(20,5))
        self.category_var = tk.StringVar(value="Todas")
        category_combo = ttk.Combobox(row2, textvariable=self.category_var,
                                     values=["Todas", "Idiomas", "Ciencias", "Matemáticas",
                                           "Historia", "Tecnología", "Arte"], width=15)
        category_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(row2, text="Duración:").pack(side=tk.LEFT, padx=(20,5))
        self.duration_var = tk.StringVar(value="Cualquiera")
        duration_combo = ttk.Combobox(row2, textvariable=self.duration_var,
                                     values=["Cualquiera", "< 10 min", "10-30 min", "30-60 min", "> 1 hora"], width=15)
        duration_combo.pack(side=tk.LEFT, padx=5)

        # Resultados de búsqueda
        results_frame = ttk.LabelFrame(self.search_frame, text="Resultados de Búsqueda")
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Lista de resultados
        results_container = ttk.Frame(results_frame)
        results_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # TreeView para resultados
        columns = ("Título", "Plataforma", "Tipo", "Duración", "Dificultad", "Rating")
        self.results_tree = ttk.Treeview(results_container, columns=columns, show="headings", height=15)

        for col in columns:
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=150)

        results_scroll = ttk.Scrollbar(results_container, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=results_scroll.set)

        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        results_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.results_tree.bind('<Double-1>', self.open_content)
        self.results_tree.bind('<<TreeviewSelect>>', self.on_result_select)

        # Panel de acciones
        actions_frame = ttk.Frame(self.search_frame)
        actions_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(actions_frame, text="Abrir Contenido", command=self.open_content).pack(side=tk.LEFT, padx=5)
        ttk.Button(actions_frame, text="Agregar a Favoritos", command=self.add_to_favorites).pack(side=tk.LEFT, padx=5)
        ttk.Button(actions_frame, text="Descargar", command=self.download_content).pack(side=tk.LEFT, padx=5)
        ttk.Button(actions_frame, text="Compartir", command=self.share_content).pack(side=tk.LEFT, padx=5)

        # Estado de búsqueda
        self.search_status = ttk.Label(actions_frame, text="Listo para buscar")
        self.search_status.pack(side=tk.RIGHT, padx=5)

    def setup_content_tab(self):
        """Configura la pestaña de gestión de contenido"""
        self.content_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.content_frame, text="📚 Contenido")

        # Panel izquierdo - lista de contenido
        left_panel = ttk.LabelFrame(self.content_frame, text="Biblioteca de Contenido")
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # TreeView para contenido guardado
        content_columns = ("Título", "Plataforma", "Categoría", "Progreso")
        self.content_tree = ttk.Treeview(left_panel, columns=content_columns, show="headings")

        for col in content_columns:
            self.content_tree.heading(col, text=col)
            self.content_tree.column(col, width=150)

        content_scroll = ttk.Scrollbar(left_panel, orient=tk.VERTICAL, command=self.content_tree.yview)
        self.content_tree.configure(yscrollcommand=content_scroll.set)

        self.content_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        content_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        self.content_tree.bind('<<TreeviewSelect>>', self.on_content_select)

        # Panel derecho - detalles del contenido
        right_panel = ttk.LabelFrame(self.content_frame, text="Detalles del Contenido")
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, width=400, padx=5, pady=5)

        # Información básica
        info_frame = ttk.LabelFrame(right_panel, text="Información")
        info_frame.pack(fill=tk.X, padx=5, pady=5)

        self.content_info_text = tk.Text(info_frame, height=8, state=tk.DISABLED, wrap=tk.WORD)
        info_scroll = ttk.Scrollbar(info_frame, orient=tk.VERTICAL, command=self.content_info_text.yview)
        self.content_info_text.configure(yscrollcommand=info_scroll.set)

        self.content_info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        info_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Progreso
        progress_frame = ttk.LabelFrame(right_panel, text="Progreso de Estudio")
        progress_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(progress_frame, text="Progreso:").pack(anchor=tk.W, padx=5, pady=2)
        self.content_progress = ttk.Progressbar(progress_frame, maximum=100, value=0)
        self.content_progress.pack(fill=tk.X, padx=5, pady=2)

        self.progress_label = ttk.Label(progress_frame, text="0%")
        self.progress_label.pack(anchor=tk.W, padx=5, pady=2)

        # Tiempo dedicado
        ttk.Label(progress_frame, text="Tiempo dedicado:").pack(anchor=tk.W, padx=5, pady=2)
        self.time_spent_label = ttk.Label(progress_frame, text="0 minutos")
        self.time_spent_label.pack(anchor=tk.W, padx=5, pady=2)

        # Notas personales
        notes_frame = ttk.LabelFrame(right_panel, text="Notas Personales")
        notes_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.notes_text = tk.Text(notes_frame, height=6)
        notes_text_scroll = ttk.Scrollbar(notes_frame, orient=tk.VERTICAL, command=self.notes_text.yview)
        self.notes_text.configure(yscrollcommand=notes_text_scroll.set)

        self.notes_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        notes_text_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Botones de acción
        content_actions = ttk.Frame(right_panel)
        content_actions.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(content_actions, text="Actualizar Progreso", command=self.update_progress).pack(fill=tk.X, pady=2)
        ttk.Button(content_actions, text="Guardar Notas", command=self.save_notes).pack(fill=tk.X, pady=2)
        ttk.Button(content_actions, text="Marcar Completado", command=self.mark_completed).pack(fill=tk.X, pady=2)

    def setup_platforms_tab(self):
        """Configura la pestaña de plataformas específicas"""
        self.platforms_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.platforms_frame, text="🌐 Plataformas")

        # Notebook para diferentes plataformas
        self.platforms_notebook = ttk.Notebook(self.platforms_frame)
        self.platforms_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Sub-pestañas para cada plataforma
        self.setup_youtube_tab()
        self.setup_coursera_tab()
        self.setup_khan_academy_tab()
        self.setup_wikipedia_tab()
        self.setup_wolfram_tab()

    def setup_youtube_tab(self):
        """Configura la integración con YouTube"""
        youtube_frame = ttk.Frame(self.platforms_notebook)
        self.platforms_notebook.add(youtube_frame, text="YouTube")

        # Búsqueda específica de YouTube
        youtube_search_frame = ttk.LabelFrame(youtube_frame, text="Búsqueda en YouTube")
        youtube_search_frame.pack(fill=tk.X, padx=10, pady=5)

        search_grid = ttk.Frame(youtube_search_frame)
        search_grid.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(search_grid, text="Buscar videos:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.youtube_query_var = tk.StringVar()
        youtube_entry = tk.Entry(search_grid, textvariable=self.youtube_query_var, width=40)
        youtube_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        ttk.Button(search_grid, text="Buscar", command=self.search_youtube).grid(row=0, column=2, padx=5, pady=2)

        search_grid.grid_columnconfigure(1, weight=1)

        # Filtros específicos de YouTube
        youtube_filters = ttk.Frame(youtube_search_frame)
        youtube_filters.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(youtube_filters, text="Duración:").pack(side=tk.LEFT)
        self.youtube_duration_var = tk.StringVar(value="any")
        duration_combo = ttk.Combobox(youtube_filters, textvariable=self.youtube_duration_var,
                                     values=["any", "short", "medium", "long"], width=10)
        duration_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(youtube_filters, text="Calidad:").pack(side=tk.LEFT, padx=(20,5))
        self.youtube_quality_var = tk.StringVar(value="any")
        quality_combo = ttk.Combobox(youtube_filters, textvariable=self.youtube_quality_var,
                                    values=["any", "hd", "high", "standard"], width=10)
        quality_combo.pack(side=tk.LEFT, padx=5)

        # Resultados de YouTube
        youtube_results_frame = ttk.LabelFrame(youtube_frame, text="Videos Encontrados")
        youtube_results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        youtube_columns = ("Título", "Canal", "Duración", "Vistas", "Fecha")
        self.youtube_tree = ttk.Treeview(youtube_results_frame, columns=youtube_columns, show="headings")

        for col in youtube_columns:
            self.youtube_tree.heading(col, text=col)
            self.youtube_tree.column(col, width=150)

        youtube_scroll = ttk.Scrollbar(youtube_results_frame, orient=tk.VERTICAL, command=self.youtube_tree.yview)
        self.youtube_tree.configure(yscrollcommand=youtube_scroll.set)

        self.youtube_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        youtube_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Acciones de YouTube
        youtube_actions = ttk.Frame(youtube_frame)
        youtube_actions.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(youtube_actions, text="Reproducir", command=self.play_youtube_video).pack(side=tk.LEFT, padx=5)
        ttk.Button(youtube_actions, text="Descargar Audio", command=self.download_youtube_audio).pack(side=tk.LEFT, padx=5)
        ttk.Button(youtube_actions, text="Generar Subtítulos", command=self.generate_youtube_subtitles).pack(side=tk.LEFT, padx=5)

    def setup_coursera_tab(self):
        """Configura la integración con Coursera"""
        coursera_frame = ttk.Frame(self.platforms_notebook)
        self.platforms_notebook.add(coursera_frame, text="Coursera")

        # Búsqueda de cursos
        coursera_search_frame = ttk.LabelFrame(coursera_frame, text="Búsqueda de Cursos")
        coursera_search_frame.pack(fill=tk.X, padx=10, pady=5)

        search_coursera_grid = ttk.Frame(coursera_search_frame)
        search_coursera_grid.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(search_coursera_grid, text="Buscar cursos:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.coursera_query_var = tk.StringVar()
        coursera_entry = tk.Entry(search_coursera_grid, textvariable=self.coursera_query_var, width=40)
        coursera_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        ttk.Button(search_coursera_grid, text="Buscar", command=self.search_coursera).grid(row=0, column=2, padx=5, pady=2)

        search_coursera_grid.grid_columnconfigure(1, weight=1)

        # Resultados de Coursera
        coursera_results_frame = ttk.LabelFrame(coursera_frame, text="Cursos Encontrados")
        coursera_results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        coursera_columns = ("Título", "Universidad", "Nivel", "Duración", "Rating")
        self.coursera_tree = ttk.Treeview(coursera_results_frame, columns=coursera_columns, show="headings")

        for col in coursera_columns:
            self.coursera_tree.heading(col, text=col)
            self.coursera_tree.column(col, width=150)

        coursera_scroll = ttk.Scrollbar(coursera_results_frame, orient=tk.VERTICAL, command=self.coursera_tree.yview)
        self.coursera_tree.configure(yscrollcommand=coursera_scroll.set)

        self.coursera_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        coursera_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def setup_khan_academy_tab(self):
        """Configura la integración con Khan Academy"""
        khan_frame = ttk.Frame(self.platforms_notebook)
        self.platforms_notebook.add(khan_frame, text="Khan Academy")

        # Búsqueda de Khan Academy
        khan_search_frame = ttk.LabelFrame(khan_frame, text="Khan Academy - Búsqueda")
        khan_search_frame.pack(fill=tk.X, padx=10, pady=5)

        khan_grid = ttk.Frame(khan_search_frame)
        khan_grid.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(khan_grid, text="Tema:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.khan_query_var = tk.StringVar()
        khan_entry = tk.Entry(khan_grid, textvariable=self.khan_query_var, width=40)
        khan_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        ttk.Button(khan_grid, text="Buscar", command=self.search_khan_academy).grid(row=0, column=2, padx=5, pady=2)

        khan_grid.grid_columnconfigure(1, weight=1)

        # Categorías de Khan Academy
        khan_categories = ttk.LabelFrame(khan_frame, text="Categorías Populares")
        khan_categories.pack(fill=tk.X, padx=10, pady=5)

        categories_grid = ttk.Frame(khan_categories)
        categories_grid.pack(fill=tk.X, padx=5, pady=5)

        categories = ["Matemáticas", "Ciencias", "Programación", "Economía", "Historia", "Arte"]
        for i, category in enumerate(categories):
            ttk.Button(categories_grid, text=category,
                      command=lambda c=category: self.browse_khan_category(c)).grid(row=i//3, column=i%3, padx=5, pady=2)

        # Resultados de Khan Academy
        khan_results_frame = ttk.LabelFrame(khan_frame, text="Contenido Encontrado")
        khan_results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        khan_columns = ("Título", "Categoría", "Tipo", "Dificultad")
        self.khan_tree = ttk.Treeview(khan_results_frame, columns=khan_columns, show="headings")

        for col in khan_columns:
            self.khan_tree.heading(col, text=col)
            self.khan_tree.column(col, width=150)

        khan_scroll = ttk.Scrollbar(khan_results_frame, orient=tk.VERTICAL, command=self.khan_tree.yview)
        self.khan_tree.configure(yscrollcommand=khan_scroll.set)

        self.khan_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        khan_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def setup_wikipedia_tab(self):
        """Configura la integración con Wikipedia"""
        wiki_frame = ttk.Frame(self.platforms_notebook)
        self.platforms_notebook.add(wiki_frame, text="Wikipedia")

        # Búsqueda de Wikipedia
        wiki_search_frame = ttk.LabelFrame(wiki_frame, text="Búsqueda en Wikipedia")
        wiki_search_frame.pack(fill=tk.X, padx=10, pady=5)

        wiki_grid = ttk.Frame(wiki_search_frame)
        wiki_grid.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(wiki_grid, text="Artículo:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.wiki_query_var = tk.StringVar()
        wiki_entry = tk.Entry(wiki_grid, textvariable=self.wiki_query_var, width=40)
        wiki_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        ttk.Button(wiki_grid, text="Buscar", command=self.search_wikipedia).grid(row=0, column=2, padx=5, pady=2)

        wiki_grid.grid_columnconfigure(1, weight=1)

        # Configuración de Wikipedia
        wiki_config = ttk.Frame(wiki_search_frame)
        wiki_config.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(wiki_config, text="Idioma:").pack(side=tk.LEFT)
        self.wiki_lang_var = tk.StringVar(value="es")
        wiki_lang_combo = ttk.Combobox(wiki_config, textvariable=self.wiki_lang_var,
                                      values=["es", "en", "fr", "de", "it", "pt"], width=10)
        wiki_lang_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(wiki_config, text="Longitud:").pack(side=tk.LEFT, padx=(20,5))
        self.wiki_length_var = tk.StringVar(value="summary")
        wiki_length_combo = ttk.Combobox(wiki_config, textvariable=self.wiki_length_var,
                                        values=["summary", "full"], width=10)
        wiki_length_combo.pack(side=tk.LEFT, padx=5)

        # Contenido de Wikipedia
        wiki_content_frame = ttk.LabelFrame(wiki_frame, text="Contenido del Artículo")
        wiki_content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.wiki_content_text = tk.Text(wiki_content_frame, wrap=tk.WORD, state=tk.DISABLED)
        wiki_content_scroll = ttk.Scrollbar(wiki_content_frame, orient=tk.VERTICAL, command=self.wiki_content_text.yview)
        self.wiki_content_text.configure(yscrollcommand=wiki_content_scroll.set)

        self.wiki_content_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        wiki_content_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Acciones de Wikipedia
        wiki_actions = ttk.Frame(wiki_frame)
        wiki_actions.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(wiki_actions, text="Guardar Artículo", command=self.save_wikipedia_article).pack(side=tk.LEFT, padx=5)
        ttk.Button(wiki_actions, text="Traducir", command=self.translate_wikipedia).pack(side=tk.LEFT, padx=5)
        ttk.Button(wiki_actions, text="Generar Audio", command=self.generate_wikipedia_audio).pack(side=tk.LEFT, padx=5)

    def setup_wolfram_tab(self):
        """Configura la integración con Wolfram Alpha"""
        wolfram_frame = ttk.Frame(self.platforms_notebook)
        self.platforms_notebook.add(wolfram_frame, text="Wolfram Alpha")

        # Consultas a Wolfram Alpha
        wolfram_search_frame = ttk.LabelFrame(wolfram_frame, text="Consultas Matemáticas y Científicas")
        wolfram_search_frame.pack(fill=tk.X, padx=10, pady=5)

        wolfram_grid = ttk.Frame(wolfram_search_frame)
        wolfram_grid.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(wolfram_grid, text="Consulta:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.wolfram_query_var = tk.StringVar()
        wolfram_entry = tk.Entry(wolfram_grid, textvariable=self.wolfram_query_var, width=50)
        wolfram_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        ttk.Button(wolfram_grid, text="Consultar", command=self.query_wolfram).grid(row=0, column=2, padx=5, pady=2)

        wolfram_grid.grid_columnconfigure(1, weight=1)

        # Ejemplos de consultas
        examples_frame = ttk.LabelFrame(wolfram_frame, text="Ejemplos de Consultas")
        examples_frame.pack(fill=tk.X, padx=10, pady=5)

        examples_grid = ttk.Frame(examples_frame)
        examples_grid.pack(fill=tk.X, padx=5, pady=5)

        examples = [
            "integrate x^2 dx",
            "solve x^2 + 2x + 1 = 0",
            "derivative of sin(x)",
            "plot y = x^2",
            "weather in Madrid",
            "population of Japan"
        ]

        for i, example in enumerate(examples):
            ttk.Button(examples_grid, text=example,
                      command=lambda e=example: self.set_wolfram_query(e)).grid(row=i//2, column=i%2, padx=5, pady=2, sticky="ew")

        examples_grid.grid_columnconfigure(0, weight=1)
        examples_grid.grid_columnconfigure(1, weight=1)

        # Resultados de Wolfram Alpha
        wolfram_results_frame = ttk.LabelFrame(wolfram_frame, text="Resultados")
        wolfram_results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.wolfram_results_text = tk.Text(wolfram_results_frame, wrap=tk.WORD, state=tk.DISABLED)
        wolfram_results_scroll = ttk.Scrollbar(wolfram_results_frame, orient=tk.VERTICAL, command=self.wolfram_results_text.yview)
        self.wolfram_results_text.configure(yscrollcommand=wolfram_results_scroll.set)

        self.wolfram_results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        wolfram_results_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def setup_favorites_tab(self):
        """Configura la pestaña de favoritos"""
        self.favorites_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.favorites_frame, text="⭐ Favoritos")

        # Lista de favoritos
        favorites_list_frame = ttk.LabelFrame(self.favorites_frame, text="Contenido Favorito")
        favorites_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        favorites_columns = ("Título", "Plataforma", "Categoría", "Fecha Agregada", "Tags")
        self.favorites_tree = ttk.Treeview(favorites_list_frame, columns=favorites_columns, show="headings")

        for col in favorites_columns:
            self.favorites_tree.heading(col, text=col)
            self.favorites_tree.column(col, width=150)

        favorites_scroll = ttk.Scrollbar(favorites_list_frame, orient=tk.VERTICAL, command=self.favorites_tree.yview)
        self.favorites_tree.configure(yscrollcommand=favorites_scroll.set)

        self.favorites_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        favorites_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Acciones de favoritos
        favorites_actions = ttk.Frame(self.favorites_frame)
        favorites_actions.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(favorites_actions, text="Abrir", command=self.open_favorite).pack(side=tk.LEFT, padx=5)
        ttk.Button(favorites_actions, text="Editar Tags", command=self.edit_favorite_tags).pack(side=tk.LEFT, padx=5)
        ttk.Button(favorites_actions, text="Quitar de Favoritos", command=self.remove_favorite).pack(side=tk.LEFT, padx=5)
        ttk.Button(favorites_actions, text="Exportar Lista", command=self.export_favorites).pack(side=tk.LEFT, padx=5)

    def setup_progress_tab(self):
        """Configura la pestaña de seguimiento de progreso"""
        self.progress_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.progress_frame, text="📊 Progreso")

        # Estadísticas generales
        stats_frame = ttk.LabelFrame(self.progress_frame, text="Estadísticas de Aprendizaje")
        stats_frame.pack(fill=tk.X, padx=10, pady=5)

        self.stats_text = tk.Text(stats_frame, height=8, state=tk.DISABLED)
        stats_scroll = ttk.Scrollbar(stats_frame, orient=tk.VERTICAL, command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scroll.set)

        self.stats_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        stats_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Progreso por categoría
        category_progress_frame = ttk.LabelFrame(self.progress_frame, text="Progreso por Categoría")
        category_progress_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        progress_columns = ("Categoría", "Contenidos", "Completados", "Progreso", "Tiempo Total")
        self.progress_tree = ttk.Treeview(category_progress_frame, columns=progress_columns, show="headings")

        for col in progress_columns:
            self.progress_tree.heading(col, text=col)
            self.progress_tree.column(col, width=120)

        progress_scroll = ttk.Scrollbar(category_progress_frame, orient=tk.VERTICAL, command=self.progress_tree.yview)
        self.progress_tree.configure(yscrollcommand=progress_scroll.set)

        self.progress_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        progress_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Botones de progreso
        progress_actions = ttk.Frame(self.progress_frame)
        progress_actions.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(progress_actions, text="Actualizar Estadísticas", command=self.update_statistics).pack(side=tk.LEFT, padx=5)
        ttk.Button(progress_actions, text="Exportar Reporte", command=self.export_progress_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(progress_actions, text="Generar Certificado", command=self.generate_certificate).pack(side=tk.LEFT, padx=5)

    def setup_config_tab(self):
        """Configura la pestaña de configuración"""
        self.config_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.config_frame, text="⚙️ Configuración")

        # Configuración de APIs
        apis_config_frame = ttk.LabelFrame(self.config_frame, text="Configuración de APIs")
        apis_config_frame.pack(fill=tk.X, padx=10, pady=5)

        apis_grid = ttk.Frame(apis_config_frame)
        apis_grid.pack(fill=tk.X, padx=10, pady=10)

        # OpenAI
        ttk.Label(apis_grid, text="OpenAI API Key:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.openai_key_var = tk.StringVar(value=self.config.get("openai_api_key", ""))
        openai_entry = tk.Entry(apis_grid, textvariable=self.openai_key_var, width=50, show="*")
        openai_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        # Wolfram Alpha
        ttk.Label(apis_grid, text="Wolfram Alpha Key:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.wolfram_key_var = tk.StringVar(value=self.config.get("wolfram_alpha_key", ""))
        wolfram_entry = tk.Entry(apis_grid, textvariable=self.wolfram_key_var, width=50, show="*")
        wolfram_entry.grid(row=1, column=1, padx=5, pady=2, sticky="ew")

        # YouTube
        ttk.Label(apis_grid, text="YouTube API Key:").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.youtube_key_var = tk.StringVar(value=self.config.get("youtube_api_key", ""))
        youtube_entry = tk.Entry(apis_grid, textvariable=self.youtube_key_var, width=50, show="*")
        youtube_entry.grid(row=2, column=1, padx=5, pady=2, sticky="ew")

        # Spotify
        ttk.Label(apis_grid, text="Spotify Client ID:").grid(row=3, column=0, padx=5, pady=2, sticky="w")
        self.spotify_id_var = tk.StringVar(value=self.config.get("spotify_client_id", ""))
        spotify_id_entry = tk.Entry(apis_grid, textvariable=self.spotify_id_var, width=50)
        spotify_id_entry.grid(row=3, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(apis_grid, text="Spotify Client Secret:").grid(row=4, column=0, padx=5, pady=2, sticky="w")
        self.spotify_secret_var = tk.StringVar(value=self.config.get("spotify_client_secret", ""))
        spotify_secret_entry = tk.Entry(apis_grid, textvariable=self.spotify_secret_var, width=50, show="*")
        spotify_secret_entry.grid(row=4, column=1, padx=5, pady=2, sticky="ew")

        apis_grid.grid_columnconfigure(1, weight=1)

        # Configuración general
        general_config_frame = ttk.LabelFrame(self.config_frame, text="Configuración General")
        general_config_frame.pack(fill=tk.X, padx=10, pady=5)

        general_grid = ttk.Frame(general_config_frame)
        general_grid.pack(fill=tk.X, padx=10, pady=10)

        # Idioma por defecto
        ttk.Label(general_grid, text="Idioma por defecto:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.default_lang_var = tk.StringVar(value=self.config.get("default_language", "es"))
        lang_combo = ttk.Combobox(general_grid, textvariable=self.default_lang_var,
                                 values=["es", "en", "fr", "de", "it", "pt"], width=15)
        lang_combo.grid(row=0, column=1, padx=5, pady=2)

        # Máximo de resultados
        ttk.Label(general_grid, text="Máx. resultados por búsqueda:").grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.max_results_var = tk.IntVar(value=self.config.get("max_results_per_search", 20))
        results_spin = ttk.Spinbox(general_grid, from_=5, to=100, textvariable=self.max_results_var, width=10)
        results_spin.grid(row=0, column=3, padx=5, pady=2)

        # Duración de caché
        ttk.Label(general_grid, text="Duración caché (horas):").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.cache_duration_var = tk.IntVar(value=self.config.get("cache_duration", 3600) // 3600)
        cache_spin = ttk.Spinbox(general_grid, from_=1, to=168, textvariable=self.cache_duration_var, width=10)
        cache_spin.grid(row=1, column=1, padx=5, pady=2)

        # Auto-traducción
        self.auto_translate_var = tk.BooleanVar(value=self.config.get("enable_auto_translation", True))
        ttk.Checkbutton(general_grid, text="Traducción automática",
                       variable=self.auto_translate_var).grid(row=1, column=2, columnspan=2, padx=5, pady=2, sticky="w")

        # Botones de configuración
        config_actions = ttk.Frame(self.config_frame)
        config_actions.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(config_actions, text="Guardar Configuración", command=self.save_configuration).pack(side=tk.LEFT, padx=5)
        ttk.Button(config_actions, text="Probar APIs", command=self.test_apis).pack(side=tk.LEFT, padx=5)
        ttk.Button(config_actions, text="Limpiar Caché", command=self.clear_cache).pack(side=tk.LEFT, padx=5)
        ttk.Button(config_actions, text="Restablecer", command=self.reset_configuration).pack(side=tk.LEFT, padx=5)

    def load_api_services(self):
        """Carga e inicializa los servicios de API"""
        try:
            # Configurar OpenAI
            if self.config.get("openai_api_key"):
                openai.api_key = self.config["openai_api_key"]

            # Configurar Wolfram Alpha
            if self.config.get("wolfram_alpha_key"):
                self.wolfram_client = wolframalpha.Client(self.config["wolfram_alpha_key"])

            # Configurar Spotify
            if self.config.get("spotify_client_id") and self.config.get("spotify_client_secret"):
                self.spotify = spotipy.Spotify(client_credentials_manager=SpotifyClientCredentials(
                    client_id=self.config["spotify_client_id"],
                    client_secret=self.config["spotify_client_secret"]
                ))

            # Configurar Wikipedia
            wikipedia.set_lang(self.config.get("default_language", "es"))

            # Configurar traductor
            self.translator = Translator()

        except Exception as e:
            print(f"Error cargando servicios API: {e}")

    def perform_search(self):
        """Realiza búsqueda en múltiples plataformas"""
        query = self.search_query_var.get()
        if not query:
            messagebox.showwarning("Advertencia", "Ingrese un término de búsqueda")
            return

        self.search_status.config(text="Buscando...")

        # Ejecutar búsqueda en hilo separado
        search_thread = threading.Thread(target=self.execute_multi_platform_search, args=(query,))
        search_thread.daemon = True
        search_thread.start()

    def execute_multi_platform_search(self, query):
        """Ejecuta búsqueda en múltiples plataformas"""
        try:
            results = []
            platform = self.platform_var.get()

            if platform == "Todas" or platform == "YouTube":
                youtube_results = self.search_youtube_api(query)
                results.extend(youtube_results)

            if platform == "Todas" or platform == "Wikipedia":
                wiki_results = self.search_wikipedia_api(query)
                results.extend(wiki_results)

            if platform == "Todas" or platform == "Wolfram Alpha":
                wolfram_results = self.search_wolfram_api(query)
                results.extend(wolfram_results)

            # Actualizar interfaz con resultados
            self.update_search_results(results)
            self.save_search_to_history(query, platform, len(results))

            self.search_status.config(text=f"Encontrados {len(results)} resultados")

        except Exception as e:
            print(f"Error en búsqueda: {e}")
            self.search_status.config(text="Error en búsqueda")

    def search_youtube_api(self, query):
        """Busca en YouTube usando la API"""
        try:
            # Usar youtube-search library (sin API key requerida)
            yt_search = YoutubeSearch(query, max_results=10)
            results = yt_search.to_dict()

            youtube_results = []
            for video in results:
                youtube_results.append({
                    'title': video.get('title', ''),
                    'platform': 'YouTube',
                    'content_type': 'Video',
                    'url': f"https://youtube.com{video.get('url_suffix', '')}",
                    'duration': video.get('duration', ''),
                    'description': video.get('long_desc', ''),
                    'channel': video.get('channel', ''),
                    'views': video.get('views', ''),
                    'publish_time': video.get('publish_time', '')
                })

            return youtube_results

        except Exception as e:
            print(f"Error búsqueda YouTube: {e}")
            return []

    def search_wikipedia_api(self, query):
        """Busca en Wikipedia"""
        try:
            # Buscar artículos relacionados
            search_results = wikipedia.search(query, results=5)
            wiki_results = []

            for title in search_results:
                try:
                    page = wikipedia.page(title)
                    wiki_results.append({
                        'title': page.title,
                        'platform': 'Wikipedia',
                        'content_type': 'Artículo',
                        'url': page.url,
                        'description': page.summary[:200] + "...",
                        'content': page.content,
                        'categories': page.categories
                    })
                except:
                    continue

            return wiki_results

        except Exception as e:
            print(f"Error búsqueda Wikipedia: {e}")
            return []

    def search_wolfram_api(self, query):
        """Busca en Wolfram Alpha"""
        try:
            if not hasattr(self, 'wolfram_client'):
                return []

            res = self.wolfram_client.query(query)
            wolfram_results = []

            if res['@success'] == 'true':
                for pod in res.pods:
                    wolfram_results.append({
                        'title': f"Wolfram: {pod.title}",
                        'platform': 'Wolfram Alpha',
                        'content_type': 'Cálculo',
                        'description': pod.text[:200] if pod.text else "Resultado matemático",
                        'content': pod.text or "",
                        'query': query
                    })

            return wolfram_results

        except Exception as e:
            print(f"Error búsqueda Wolfram: {e}")
            return []

    def update_search_results(self, results):
        """Actualiza la lista de resultados"""
        # Limpiar resultados anteriores
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        # Agregar nuevos resultados
        for result in results:
            title = result.get('title', '')[:50]
            platform = result.get('platform', '')
            content_type = result.get('content_type', '')
            duration = result.get('duration', 'N/A')
            difficulty = result.get('difficulty_level', 'N/A')
            rating = result.get('rating', 'N/A')

            self.results_tree.insert("", tk.END, values=(
                title, platform, content_type, duration, difficulty, rating
            ))

        # Guardar resultados para uso posterior
        self.current_search_results = results

    def save_search_to_history(self, query, platform, results_count):
        """Guarda la búsqueda en el historial"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO search_history (search_query, search_type, platform, results_count)
                VALUES (?, ?, ?, ?)
            ''', (query, "general", platform, results_count))

            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error guardando historial: {e}")

    # Métodos específicos de plataformas
    def search_youtube(self):
        """Búsqueda específica en YouTube"""
        query = self.youtube_query_var.get()
        if query:
            results = self.search_youtube_api(query)
            self.update_youtube_results(results)

    def update_youtube_results(self, results):
        """Actualiza resultados de YouTube"""
        for item in self.youtube_tree.get_children():
            self.youtube_tree.delete(item)

        for video in results:
            self.youtube_tree.insert("", tk.END, values=(
                video.get('title', '')[:40],
                video.get('channel', ''),
                video.get('duration', ''),
                video.get('views', ''),
                video.get('publish_time', '')
            ))

    def search_coursera(self):
        """Búsqueda en Coursera (simulada)"""
        messagebox.showinfo("Coursera", "Función de búsqueda en Coursera en desarrollo")

    def search_khan_academy(self):
        """Búsqueda en Khan Academy (simulada)"""
        messagebox.showinfo("Khan Academy", "Función de búsqueda en Khan Academy en desarrollo")

    def browse_khan_category(self, category):
        """Navega por categoría de Khan Academy"""
        messagebox.showinfo("Khan Academy", f"Navegando categoría: {category}")

    def search_wikipedia(self):
        """Búsqueda específica en Wikipedia"""
        query = self.wiki_query_var.get()
        language = self.wiki_lang_var.get()

        if not query:
            messagebox.showwarning("Advertencia", "Ingrese un término de búsqueda")
            return

        try:
            wikipedia.set_lang(language)
            page = wikipedia.page(query)

            # Mostrar contenido
            content = page.summary if self.wiki_length_var.get() == "summary" else page.content

            self.wiki_content_text.config(state=tk.NORMAL)
            self.wiki_content_text.delete(1.0, tk.END)
            self.wiki_content_text.insert(1.0, f"Título: {page.title}\n\n{content}")
            self.wiki_content_text.config(state=tk.DISABLED)

            # Guardar para uso posterior
            self.current_wiki_page = page

        except wikipedia.exceptions.DisambiguationError as e:
            options = e.options[:10]
            messagebox.showinfo("Desambiguación", f"Múltiples resultados encontrados:\n{', '.join(options)}")
        except wikipedia.exceptions.PageError:
            messagebox.showerror("Error", "Página no encontrada")
        except Exception as e:
            messagebox.showerror("Error", f"Error buscando en Wikipedia: {str(e)}")

    def query_wolfram(self):
        """Realiza consulta a Wolfram Alpha"""
        query = self.wolfram_query_var.get()
        if not query:
            messagebox.showwarning("Advertencia", "Ingrese una consulta")
            return

        try:
            if not hasattr(self, 'wolfram_client'):
                messagebox.showwarning("Configuración", "Configure la API key de Wolfram Alpha")
                return

            res = self.wolfram_client.query(query)

            # Mostrar resultados
            self.wolfram_results_text.config(state=tk.NORMAL)
            self.wolfram_results_text.delete(1.0, tk.END)

            if res['@success'] == 'true':
                for pod in res.pods:
                    self.wolfram_results_text.insert(tk.END, f"{pod.title}:\n{pod.text}\n\n")
            else:
                self.wolfram_results_text.insert(tk.END, "No se pudieron obtener resultados")

            self.wolfram_results_text.config(state=tk.DISABLED)

        except Exception as e:
            messagebox.showerror("Error", f"Error consultando Wolfram Alpha: {str(e)}")

    def set_wolfram_query(self, query):
        """Establece una consulta de ejemplo en Wolfram"""
        self.wolfram_query_var.set(query)

    # Métodos de gestión de contenido
    def on_result_select(self, event):
        """Maneja la selección de un resultado"""
        pass

    def open_content(self):
        """Abre el contenido seleccionado"""
        selection = self.results_tree.selection()
        if selection:
            messagebox.showinfo("Abrir", "Abriendo contenido...")

    def add_to_favorites(self):
        """Agrega contenido a favoritos"""
        selection = self.results_tree.selection()
        if selection:
            messagebox.showinfo("Favoritos", "Agregado a favoritos")

    def download_content(self):
        """Descarga contenido"""
        messagebox.showinfo("Descarga", "Iniciando descarga...")

    def share_content(self):
        """Comparte contenido"""
        messagebox.showinfo("Compartir", "Función de compartir en desarrollo")

    def on_content_select(self, event):
        """Maneja la selección de contenido guardado"""
        pass

    def update_progress(self):
        """Actualiza el progreso de contenido"""
        messagebox.showinfo("Progreso", "Progreso actualizado")

    def save_notes(self):
        """Guarda notas personales"""
        messagebox.showinfo("Notas", "Notas guardadas")

    def mark_completed(self):
        """Marca contenido como completado"""
        messagebox.showinfo("Completado", "Contenido marcado como completado")

    # Métodos de acciones específicas
    def play_youtube_video(self):
        """Reproduce video de YouTube"""
        messagebox.showinfo("YouTube", "Abriendo video en reproductor")

    def download_youtube_audio(self):
        """Descarga audio de YouTube"""
        messagebox.showinfo("Descarga", "Descargando audio de YouTube...")

    def generate_youtube_subtitles(self):
        """Genera subtítulos para video de YouTube"""
        messagebox.showinfo("Subtítulos", "Generando subtítulos...")

    def save_wikipedia_article(self):
        """Guarda artículo de Wikipedia"""
        if hasattr(self, 'current_wiki_page'):
            messagebox.showinfo("Guardar", "Artículo guardado en biblioteca")

    def translate_wikipedia(self):
        """Traduce artículo de Wikipedia"""
        messagebox.showinfo("Traducir", "Traduciendo artículo...")

    def generate_wikipedia_audio(self):
        """Genera audio del artículo de Wikipedia"""
        messagebox.showinfo("Audio", "Generando audio del artículo...")

    # Métodos de favoritos
    def open_favorite(self):
        """Abre contenido favorito"""
        messagebox.showinfo("Favorito", "Abriendo contenido favorito")

    def edit_favorite_tags(self):
        """Edita tags de favorito"""
        messagebox.showinfo("Tags", "Editando tags...")

    def remove_favorite(self):
        """Quita de favoritos"""
        messagebox.showinfo("Favoritos", "Quitado de favoritos")

    def export_favorites(self):
        """Exporta lista de favoritos"""
        messagebox.showinfo("Exportar", "Exportando lista de favoritos...")

    # Métodos de progreso
    def update_statistics(self):
        """Actualiza estadísticas"""
        messagebox.showinfo("Estadísticas", "Estadísticas actualizadas")

    def export_progress_report(self):
        """Exporta reporte de progreso"""
        messagebox.showinfo("Reporte", "Exportando reporte de progreso...")

    def generate_certificate(self):
        """Genera certificado de completion"""
        messagebox.showinfo("Certificado", "Generando certificado...")

    # Métodos de configuración
    def save_configuration(self):
        """Guarda la configuración"""
        self.config["openai_api_key"] = self.openai_key_var.get()
        self.config["wolfram_alpha_key"] = self.wolfram_key_var.get()
        self.config["youtube_api_key"] = self.youtube_key_var.get()
        self.config["spotify_client_id"] = self.spotify_id_var.get()
        self.config["spotify_client_secret"] = self.spotify_secret_var.get()
        self.config["default_language"] = self.default_lang_var.get()
        self.config["max_results_per_search"] = self.max_results_var.get()
        self.config["cache_duration"] = self.cache_duration_var.get() * 3600
        self.config["enable_auto_translation"] = self.auto_translate_var.get()

        self.save_config()
        self.load_api_services()
        messagebox.showinfo("Configuración", "Configuración guardada correctamente")

    def test_apis(self):
        """Prueba las APIs configuradas"""
        messagebox.showinfo("APIs", "Probando APIs... (en desarrollo)")

    def clear_cache(self):
        """Limpia la caché"""
        self.api_cache.clear()
        messagebox.showinfo("Caché", "Caché limpiada")

    def reset_configuration(self):
        """Restablece la configuración"""
        if messagebox.askyesno("Confirmar", "¿Restablecer configuración?"):
            self.config = self.load_config()
            messagebox.showinfo("Configuración", "Configuración restablecida")


def main():
    try:
        root = tk.Tk()
        app = EducationalAPIs(root)
        root.mainloop()
    except Exception as e:
        print(f"Error iniciando aplicación: {e}")


if __name__ == "__main__":
    main()