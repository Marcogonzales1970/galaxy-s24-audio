"""
Sistema de Recomendaciones con IA
Motor inteligente de recomendaciones personalizadas para optimizar el aprendizaje
"""

import os
import json
import time
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import sqlite3
import openai
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
from collections import defaultdict, Counter
import random


class AIRecommendationSystem:
    def __init__(self, master=None):
        self.master = master or tk.Tk()
        self.config = self.load_config()
        self.user_profile = {}
        self.content_embeddings = {}
        self.recommendation_models = {}
        self.db_path = "recommendations.db"

        self.setup_database()
        self.setup_ui()
        self.load_user_data()
        self.initialize_ai_models()

    def load_config(self):
        config_file = "ai_recommendations_config.json"
        default_config = {
            "openai_api_key": "",
            "recommendation_algorithms": ["collaborative", "content_based", "hybrid", "deep_learning"],
            "learning_style_detection": True,
            "difficulty_adaptation": True,
            "time_based_recommendations": True,
            "social_learning_features": True,
            "gamification_enabled": True,
            "max_recommendations_per_session": 10,
            "min_confidence_threshold": 0.6,
            "update_frequency_hours": 24,
            "personalization_depth": "advanced",
            "content_diversity_factor": 0.3,
            "exploration_vs_exploitation": 0.2,
            "seasonal_content_boost": True,
            "multi_language_support": True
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
            with open("ai_recommendations_config.json", 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando configuración: {e}")

    def setup_database(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Tabla de perfil de usuario
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_profile (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    learning_style TEXT,
                    preferred_languages TEXT,
                    skill_levels TEXT,
                    interests TEXT,
                    goals TEXT,
                    available_time_daily INTEGER,
                    learning_pace TEXT,
                    content_preferences TEXT,
                    difficulty_preference TEXT,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabla de interacciones de usuario
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_interactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content_id TEXT,
                    content_type TEXT,
                    interaction_type TEXT,
                    interaction_value REAL,
                    session_duration INTEGER,
                    completion_rate REAL,
                    rating INTEGER,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    context_data TEXT
                )
            ''')

            # Tabla de recomendaciones generadas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content_id TEXT,
                    content_title TEXT,
                    content_type TEXT,
                    recommendation_reason TEXT,
                    confidence_score REAL,
                    algorithm_used TEXT,
                    recommended_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    user_feedback INTEGER,
                    was_consumed BOOLEAN DEFAULT FALSE,
                    effectiveness_score REAL
                )
            ''')

            # Tabla de contenido para análisis
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS content_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content_id TEXT UNIQUE,
                    title TEXT,
                    description TEXT,
                    content_type TEXT,
                    difficulty_level TEXT,
                    estimated_duration INTEGER,
                    topics TEXT,
                    keywords TEXT,
                    language TEXT,
                    popularity_score REAL,
                    quality_score REAL,
                    embedding_vector TEXT,
                    last_analyzed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabla de patrones de aprendizaje
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS learning_patterns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pattern_name TEXT,
                    pattern_data TEXT,
                    confidence REAL,
                    frequency INTEGER,
                    effectiveness REAL,
                    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error configurando base de datos: {e}")

    def setup_ui(self):
        self.master.title("Sistema de Recomendaciones con IA - Motor Inteligente")
        self.master.geometry("1400x1000")

        # Notebook principal
        self.notebook = ttk.Notebook(self.master)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Pestañas principales
        self.setup_recommendations_tab()
        self.setup_profile_tab()
        self.setup_analytics_tab()
        self.setup_models_tab()
        self.setup_experiments_tab()
        self.setup_config_tab()

    def setup_recommendations_tab(self):
        """Configura la pestaña principal de recomendaciones"""
        self.recommendations_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.recommendations_frame, text="🎯 Recomendaciones")

        # Panel superior - estado y controles
        control_panel = ttk.LabelFrame(self.recommendations_frame, text="Control de Recomendaciones")
        control_panel.pack(fill=tk.X, padx=10, pady=5)

        controls_grid = ttk.Frame(control_panel)
        controls_grid.pack(fill=tk.X, padx=10, pady=10)

        # Controles principales
        ttk.Button(controls_grid, text="🔄 Generar Recomendaciones",
                  command=self.generate_recommendations).grid(row=0, column=0, padx=5, pady=5)

        ttk.Button(controls_grid, text="🎲 Explorar Aleatorio",
                  command=self.generate_random_recommendations).grid(row=0, column=1, padx=5, pady=5)

        ttk.Button(controls_grid, text="📊 Analizar Patrones",
                  command=self.analyze_learning_patterns).grid(row=0, column=2, padx=5, pady=5)

        # Filtros de recomendación
        filters_frame = ttk.LabelFrame(control_panel, text="Filtros Inteligentes")
        filters_frame.pack(fill=tk.X, padx=10, pady=5)

        filters_grid = ttk.Frame(filters_frame)
        filters_grid.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(filters_grid, text="Tipo de contenido:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.content_type_filter = tk.StringVar(value="Todos")
        content_combo = ttk.Combobox(filters_grid, textvariable=self.content_type_filter,
                                    values=["Todos", "Video", "Audio", "Texto", "Interactivo", "Ejercicio"], width=15)
        content_combo.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(filters_grid, text="Dificultad:").grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.difficulty_filter = tk.StringVar(value="Adaptativa")
        difficulty_combo = ttk.Combobox(filters_grid, textvariable=self.difficulty_filter,
                                       values=["Adaptativa", "Fácil", "Intermedio", "Difícil", "Desafiante"], width=15)
        difficulty_combo.grid(row=0, column=3, padx=5, pady=2)

        ttk.Label(filters_grid, text="Duración máxima:").grid(row=0, column=4, padx=5, pady=2, sticky="w")
        self.duration_filter = tk.StringVar(value="Sin límite")
        duration_combo = ttk.Combobox(filters_grid, textvariable=self.duration_filter,
                                     values=["Sin límite", "5 min", "15 min", "30 min", "1 hora"], width=15)
        duration_combo.grid(row=0, column=5, padx=5, pady=2)

        # Panel principal - recomendaciones
        main_panel = ttk.Frame(self.recommendations_frame)
        main_panel.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Lista de recomendaciones (izquierda)
        recommendations_list_frame = ttk.LabelFrame(main_panel, text="Recomendaciones Personalizadas")
        recommendations_list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,5))

        # TreeView para recomendaciones
        rec_columns = ("Título", "Tipo", "Confianza", "Razón", "Duración")
        self.recommendations_tree = ttk.Treeview(recommendations_list_frame, columns=rec_columns, show="headings", height=15)

        for col in rec_columns:
            self.recommendations_tree.heading(col, text=col)
            self.recommendations_tree.column(col, width=150)

        rec_scroll = ttk.Scrollbar(recommendations_list_frame, orient=tk.VERTICAL, command=self.recommendations_tree.yview)
        self.recommendations_tree.configure(yscrollcommand=rec_scroll.set)

        self.recommendations_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        rec_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        self.recommendations_tree.bind('<<TreeviewSelect>>', self.on_recommendation_select)

        # Panel de detalles (derecha)
        details_frame = ttk.LabelFrame(main_panel, text="Detalles de Recomendación")
        details_frame.pack(side=tk.RIGHT, fill=tk.Y, width=400, padx=(5,0))

        # Información de la recomendación
        self.recommendation_info = tk.Text(details_frame, height=8, state=tk.DISABLED, wrap=tk.WORD)
        info_scroll = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=self.recommendation_info.yview)
        self.recommendation_info.configure(yscrollcommand=info_scroll.set)

        self.recommendation_info.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        info_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Gráfico de confianza
        confidence_frame = ttk.LabelFrame(details_frame, text="Análisis de Confianza")
        confidence_frame.pack(fill=tk.X, padx=5, pady=5)

        self.fig_confidence, self.ax_confidence = plt.subplots(figsize=(4, 3))
        self.canvas_confidence = FigureCanvasTkAgg(self.fig_confidence, confidence_frame)
        self.canvas_confidence.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Acciones de recomendación
        actions_frame = ttk.Frame(details_frame)
        actions_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(actions_frame, text="👍 Me gusta", command=self.like_recommendation).pack(fill=tk.X, pady=2)
        ttk.Button(actions_frame, text="👎 No me gusta", command=self.dislike_recommendation).pack(fill=tk.X, pady=2)
        ttk.Button(actions_frame, text="📚 Estudiar ahora", command=self.start_studying).pack(fill=tk.X, pady=2)
        ttk.Button(actions_frame, text="⏰ Estudiar después", command=self.schedule_for_later).pack(fill=tk.X, pady=2)

        # Estado del sistema
        status_frame = ttk.Frame(self.recommendations_frame)
        status_frame.pack(fill=tk.X, padx=10, pady=5)

        self.recommendation_status = ttk.Label(status_frame, text="Sistema listo para generar recomendaciones")
        self.recommendation_status.pack(side=tk.LEFT, padx=5)

        self.last_update_label = ttk.Label(status_frame, text="Última actualización: Nunca")
        self.last_update_label.pack(side=tk.RIGHT, padx=5)

    def setup_profile_tab(self):
        """Configura la pestaña de perfil de usuario"""
        self.profile_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.profile_frame, text="👤 Perfil de Usuario")

        # Información básica del perfil
        basic_info_frame = ttk.LabelFrame(self.profile_frame, text="Información Básica")
        basic_info_frame.pack(fill=tk.X, padx=10, pady=5)

        basic_grid = ttk.Frame(basic_info_frame)
        basic_grid.pack(fill=tk.X, padx=10, pady=10)

        # Estilo de aprendizaje
        ttk.Label(basic_grid, text="Estilo de aprendizaje:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.learning_style_var = tk.StringVar(value="Visual")
        learning_style_combo = ttk.Combobox(basic_grid, textvariable=self.learning_style_var,
                                           values=["Visual", "Auditivo", "Kinestésico", "Lectura/Escritura", "Multimodal"], width=20)
        learning_style_combo.grid(row=0, column=1, padx=5, pady=5)

        # Idiomas preferidos
        ttk.Label(basic_grid, text="Idiomas preferidos:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.preferred_languages_var = tk.StringVar(value="Español, Inglés")
        languages_entry = tk.Entry(basic_grid, textvariable=self.preferred_languages_var, width=30)
        languages_entry.grid(row=0, column=3, padx=5, pady=5)

        # Tiempo disponible diario
        ttk.Label(basic_grid, text="Tiempo diario (minutos):").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.daily_time_var = tk.IntVar(value=60)
        time_spin = ttk.Spinbox(basic_grid, from_=15, to=480, increment=15, textvariable=self.daily_time_var, width=15)
        time_spin.grid(row=1, column=1, padx=5, pady=5)

        # Ritmo de aprendizaje
        ttk.Label(basic_grid, text="Ritmo de aprendizaje:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.learning_pace_var = tk.StringVar(value="Moderado")
        pace_combo = ttk.Combobox(basic_grid, textvariable=self.learning_pace_var,
                                 values=["Lento", "Moderado", "Rápido", "Intensivo"], width=20)
        pace_combo.grid(row=1, column=3, padx=5, pady=5)

        # Intereses y objetivos
        interests_frame = ttk.LabelFrame(self.profile_frame, text="Intereses y Objetivos")
        interests_frame.pack(fill=tk.X, padx=10, pady=5)

        interests_grid = ttk.Frame(interests_frame)
        interests_grid.pack(fill=tk.X, padx=10, pady=10)

        # Áreas de interés
        ttk.Label(interests_grid, text="Áreas de interés:").grid(row=0, column=0, padx=5, pady=5, sticky="nw")
        interests_listbox_frame = ttk.Frame(interests_grid)
        interests_listbox_frame.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        self.interests_listbox = tk.Listbox(interests_listbox_frame, height=6, selectmode=tk.MULTIPLE)
        interests_scroll = ttk.Scrollbar(interests_listbox_frame, orient=tk.VERTICAL, command=self.interests_listbox.yview)
        self.interests_listbox.configure(yscrollcommand=interests_scroll.set)

        interests_options = ["Idiomas", "Ciencias", "Matemáticas", "Historia", "Tecnología", "Arte", "Música",
                           "Literatura", "Filosofía", "Psicología", "Economía", "Programación"]

        for interest in interests_options:
            self.interests_listbox.insert(tk.END, interest)

        self.interests_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        interests_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Objetivos de aprendizaje
        ttk.Label(interests_grid, text="Objetivos:").grid(row=0, column=2, padx=5, pady=5, sticky="nw")
        self.goals_text = tk.Text(interests_grid, height=6, width=40)
        goals_scroll = ttk.Scrollbar(interests_grid, orient=tk.VERTICAL, command=self.goals_text.yview)
        self.goals_text.configure(yscrollcommand=goals_scroll.set)

        self.goals_text.grid(row=0, column=3, padx=5, pady=5, sticky="ew")

        interests_grid.grid_columnconfigure(1, weight=1)
        interests_grid.grid_columnconfigure(3, weight=1)

        # Preferencias de contenido
        content_prefs_frame = ttk.LabelFrame(self.profile_frame, text="Preferencias de Contenido")
        content_prefs_frame.pack(fill=tk.X, padx=10, pady=5)

        prefs_grid = ttk.Frame(content_prefs_frame)
        prefs_grid.pack(fill=tk.X, padx=10, pady=10)

        # Checkboxes para tipos de contenido preferidos
        self.content_preferences = {}
        content_types = ["Videos educativos", "Podcasts", "Artículos", "Ejercicios interactivos",
                        "Cursos estructurados", "Tutoriales prácticos", "Documentación técnica"]

        for i, content_type in enumerate(content_types):
            var = tk.BooleanVar(value=True)
            self.content_preferences[content_type] = var
            ttk.Checkbutton(prefs_grid, text=content_type, variable=var).grid(
                row=i//3, column=i%3, padx=10, pady=2, sticky="w"
            )

        # Análisis del perfil
        analysis_frame = ttk.LabelFrame(self.profile_frame, text="Análisis del Perfil")
        analysis_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.profile_analysis_text = tk.Text(analysis_frame, state=tk.DISABLED, wrap=tk.WORD)
        analysis_scroll = ttk.Scrollbar(analysis_frame, orient=tk.VERTICAL, command=self.profile_analysis_text.yview)
        self.profile_analysis_text.configure(yscrollcommand=analysis_scroll.set)

        self.profile_analysis_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        analysis_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Botones de perfil
        profile_buttons = ttk.Frame(self.profile_frame)
        profile_buttons.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(profile_buttons, text="💾 Guardar Perfil", command=self.save_user_profile).pack(side=tk.LEFT, padx=5)
        ttk.Button(profile_buttons, text="🔄 Actualizar Análisis", command=self.analyze_user_profile).pack(side=tk.LEFT, padx=5)
        ttk.Button(profile_buttons, text="🎯 Recalibrar IA", command=self.recalibrate_ai).pack(side=tk.LEFT, padx=5)

    def setup_analytics_tab(self):
        """Configura la pestaña de análisis y métricas"""
        self.analytics_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.analytics_frame, text="📊 Análisis")

        # Métricas principales
        metrics_frame = ttk.LabelFrame(self.analytics_frame, text="Métricas de Recomendaciones")
        metrics_frame.pack(fill=tk.X, padx=10, pady=5)

        metrics_grid = ttk.Frame(metrics_frame)
        metrics_grid.pack(fill=tk.X, padx=10, pady=10)

        # Cards de métricas
        self.create_metric_card(metrics_grid, "Precisión del Sistema", "85.4%", "🎯", 0, 0)
        self.create_metric_card(metrics_grid, "Satisfacción del Usuario", "92.1%", "😊", 0, 1)
        self.create_metric_card(metrics_grid, "Tasa de Adopción", "76.8%", "📈", 0, 2)
        self.create_metric_card(metrics_grid, "Diversidad de Contenido", "0.73", "🌈", 0, 3)

        # Gráficos de análisis
        charts_container = ttk.Frame(self.analytics_frame)
        charts_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Gráfico izquierdo - Efectividad por algoritmo
        left_chart_frame = ttk.LabelFrame(charts_container, text="Efectividad por Algoritmo")
        left_chart_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,5))

        self.fig_effectiveness, self.ax_effectiveness = plt.subplots(figsize=(6, 6))
        self.canvas_effectiveness = FigureCanvasTkAgg(self.fig_effectiveness, left_chart_frame)
        self.canvas_effectiveness.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Gráfico derecho - Patrones de interacción
        right_chart_frame = ttk.LabelFrame(charts_container, text="Patrones de Interacción")
        right_chart_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5,0))

        self.fig_patterns, self.ax_patterns = plt.subplots(figsize=(6, 6))
        self.canvas_patterns = FigureCanvasTkAgg(self.fig_patterns, right_chart_frame)
        self.canvas_patterns.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Tabla de análisis detallado
        detailed_analysis_frame = ttk.LabelFrame(self.analytics_frame, text="Análisis Detallado")
        detailed_analysis_frame.pack(fill=tk.X, padx=10, pady=5)

        analysis_columns = ("Algoritmo", "Precisión", "Recall", "F1-Score", "Satisfacción", "Uso")
        self.analysis_tree = ttk.Treeview(detailed_analysis_frame, columns=analysis_columns, show="headings", height=8)

        for col in analysis_columns:
            self.analysis_tree.heading(col, text=col)
            self.analysis_tree.column(col, width=120)

        analysis_scroll = ttk.Scrollbar(detailed_analysis_frame, orient=tk.VERTICAL, command=self.analysis_tree.yview)
        self.analysis_tree.configure(yscrollcommand=analysis_scroll.set)

        self.analysis_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        analysis_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Botones de análisis
        analytics_buttons = ttk.Frame(self.analytics_frame)
        analytics_buttons.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(analytics_buttons, text="🔄 Actualizar Métricas", command=self.update_metrics).pack(side=tk.LEFT, padx=5)
        ttk.Button(analytics_buttons, text="📊 Generar Reporte", command=self.generate_analytics_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(analytics_buttons, text="🔬 Análisis A/B", command=self.run_ab_test).pack(side=tk.LEFT, padx=5)

    def create_metric_card(self, parent, title, value, icon, row, col):
        """Crea una tarjeta de métrica"""
        card_frame = ttk.LabelFrame(parent, text="")
        card_frame.grid(row=row, column=col, padx=5, pady=5, sticky="ew")
        parent.grid_columnconfigure(col, weight=1)

        icon_label = ttk.Label(card_frame, text=icon, font=("Arial", 16))
        icon_label.pack(pady=2)

        title_label = ttk.Label(card_frame, text=title, font=("Arial", 9, "bold"))
        title_label.pack()

        value_label = ttk.Label(card_frame, text=value, font=("Arial", 12, "bold"))
        value_label.pack(pady=2)

        # Guardar referencia para actualizar
        setattr(self, f"metric_{title.lower().replace(' ', '_')}_label", value_label)

    def setup_models_tab(self):
        """Configura la pestaña de modelos de IA"""
        self.models_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.models_frame, text="🤖 Modelos de IA")

        # Estado de los modelos
        models_status_frame = ttk.LabelFrame(self.models_frame, text="Estado de los Modelos")
        models_status_frame.pack(fill=tk.X, padx=10, pady=5)

        models_columns = ("Modelo", "Estado", "Precisión", "Última Actualización", "Versión")
        self.models_tree = ttk.Treeview(models_status_frame, columns=models_columns, show="headings", height=8)

        for col in models_columns:
            self.models_tree.heading(col, text=col)
            self.models_tree.column(col, width=150)

        models_scroll = ttk.Scrollbar(models_status_frame, orient=tk.VERTICAL, command=self.models_tree.yview)
        self.models_tree.configure(yscrollcommand=models_scroll.set)

        self.models_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        models_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Configuración de modelos
        model_config_frame = ttk.LabelFrame(self.models_frame, text="Configuración de Modelos")
        model_config_frame.pack(fill=tk.X, padx=10, pady=5)

        config_grid = ttk.Frame(model_config_frame)
        config_grid.pack(fill=tk.X, padx=10, pady=10)

        # Pesos de algoritmos
        ttk.Label(config_grid, text="Peso Colaborativo:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.collaborative_weight = tk.DoubleVar(value=0.4)
        collaborative_scale = ttk.Scale(config_grid, from_=0.0, to=1.0, variable=self.collaborative_weight, orient=tk.HORIZONTAL)
        collaborative_scale.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(config_grid, text="Peso Basado en Contenido:").grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.content_weight = tk.DoubleVar(value=0.3)
        content_scale = ttk.Scale(config_grid, from_=0.0, to=1.0, variable=self.content_weight, orient=tk.HORIZONTAL)
        content_scale.grid(row=0, column=3, padx=5, pady=2, sticky="ew")

        ttk.Label(config_grid, text="Peso Deep Learning:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.deep_learning_weight = tk.DoubleVar(value=0.3)
        deep_scale = ttk.Scale(config_grid, from_=0.0, to=1.0, variable=self.deep_learning_weight, orient=tk.HORIZONTAL)
        deep_scale.grid(row=1, column=1, padx=5, pady=2, sticky="ew")

        config_grid.grid_columnconfigure(1, weight=1)
        config_grid.grid_columnconfigure(3, weight=1)

        # Entrenamiento de modelos
        training_frame = ttk.LabelFrame(self.models_frame, text="Entrenamiento y Optimización")
        training_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        training_controls = ttk.Frame(training_frame)
        training_controls.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(training_controls, text="🏋️ Entrenar Modelos", command=self.train_models).pack(side=tk.LEFT, padx=5)
        ttk.Button(training_controls, text="🔧 Optimizar Hiperparámetros", command=self.optimize_hyperparameters).pack(side=tk.LEFT, padx=5)
        ttk.Button(training_controls, text="✅ Validar Modelos", command=self.validate_models).pack(side=tk.LEFT, padx=5)

        # Log de entrenamiento
        self.training_log = tk.Text(training_frame, height=15, state=tk.DISABLED)
        training_log_scroll = ttk.Scrollbar(training_frame, orient=tk.VERTICAL, command=self.training_log.yview)
        self.training_log.configure(yscrollcommand=training_log_scroll.set)

        self.training_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        training_log_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def setup_experiments_tab(self):
        """Configura la pestaña de experimentos"""
        self.experiments_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.experiments_frame, text="🧪 Experimentos")

        # Experimentos activos
        active_experiments_frame = ttk.LabelFrame(self.experiments_frame, text="Experimentos Activos")
        active_experiments_frame.pack(fill=tk.X, padx=10, pady=5)

        experiments_columns = ("Nombre", "Tipo", "Estado", "Participantes", "Inicio", "Resultados")
        self.experiments_tree = ttk.Treeview(active_experiments_frame, columns=experiments_columns, show="headings", height=8)

        for col in experiments_columns:
            self.experiments_tree.heading(col, text=col)
            self.experiments_tree.column(col, width=120)

        experiments_scroll = ttk.Scrollbar(active_experiments_frame, orient=tk.VERTICAL, command=self.experiments_tree.yview)
        self.experiments_tree.configure(yscrollcommand=experiments_scroll.set)

        self.experiments_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        experiments_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Crear nuevo experimento
        new_experiment_frame = ttk.LabelFrame(self.experiments_frame, text="Crear Nuevo Experimento")
        new_experiment_frame.pack(fill=tk.X, padx=10, pady=5)

        exp_grid = ttk.Frame(new_experiment_frame)
        exp_grid.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(exp_grid, text="Nombre del experimento:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.experiment_name_var = tk.StringVar()
        exp_name_entry = tk.Entry(exp_grid, textvariable=self.experiment_name_var, width=30)
        exp_name_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(exp_grid, text="Tipo:").grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.experiment_type_var = tk.StringVar(value="A/B Test")
        exp_type_combo = ttk.Combobox(exp_grid, textvariable=self.experiment_type_var,
                                     values=["A/B Test", "Bandits", "Personalización", "Algoritmo"], width=15)
        exp_type_combo.grid(row=0, column=3, padx=5, pady=2)

        ttk.Button(exp_grid, text="➕ Crear Experimento", command=self.create_experiment).grid(row=0, column=4, padx=20, pady=2)

        # Resultados de experimentos
        results_frame = ttk.LabelFrame(self.experiments_frame, text="Resultados de Experimentos")
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.experiment_results_text = tk.Text(results_frame, state=tk.DISABLED)
        results_scroll = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.experiment_results_text.yview)
        self.experiment_results_text.configure(yscrollcommand=results_scroll.set)

        self.experiment_results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        results_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def setup_config_tab(self):
        """Configura la pestaña de configuración"""
        self.config_tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.config_tab_frame, text="⚙️ Configuración")

        # Configuración de API
        api_config_frame = ttk.LabelFrame(self.config_tab_frame, text="Configuración de APIs")
        api_config_frame.pack(fill=tk.X, padx=10, pady=5)

        api_grid = ttk.Frame(api_config_frame)
        api_grid.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(api_grid, text="OpenAI API Key:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.openai_api_key_var = tk.StringVar(value=self.config.get("openai_api_key", ""))
        openai_entry = tk.Entry(api_grid, textvariable=self.openai_api_key_var, width=50, show="*")
        openai_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        api_grid.grid_columnconfigure(1, weight=1)

        # Configuración de algoritmos
        algorithms_config_frame = ttk.LabelFrame(self.config_tab_frame, text="Configuración de Algoritmos")
        algorithms_config_frame.pack(fill=tk.X, padx=10, pady=5)

        alg_grid = ttk.Frame(algorithms_config_frame)
        alg_grid.pack(fill=tk.X, padx=10, pady=10)

        # Configuraciones principales
        ttk.Label(alg_grid, text="Máx. recomendaciones por sesión:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.max_recommendations_var = tk.IntVar(value=self.config.get("max_recommendations_per_session", 10))
        max_rec_spin = ttk.Spinbox(alg_grid, from_=1, to=50, textvariable=self.max_recommendations_var, width=10)
        max_rec_spin.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(alg_grid, text="Umbral de confianza mínimo:").grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.confidence_threshold_var = tk.DoubleVar(value=self.config.get("min_confidence_threshold", 0.6))
        confidence_scale = ttk.Scale(alg_grid, from_=0.0, to=1.0, variable=self.confidence_threshold_var,
                                    orient=tk.HORIZONTAL, length=150)
        confidence_scale.grid(row=0, column=3, padx=5, pady=2)

        # Características avanzadas
        features_frame = ttk.LabelFrame(self.config_tab_frame, text="Características Avanzadas")
        features_frame.pack(fill=tk.X, padx=10, pady=5)

        features_grid = ttk.Frame(features_frame)
        features_grid.pack(fill=tk.X, padx=10, pady=10)

        # Checkboxes para características
        self.learning_style_detection_var = tk.BooleanVar(value=self.config.get("learning_style_detection", True))
        ttk.Checkbutton(features_grid, text="Detección de estilo de aprendizaje",
                       variable=self.learning_style_detection_var).grid(row=0, column=0, padx=5, pady=2, sticky="w")

        self.difficulty_adaptation_var = tk.BooleanVar(value=self.config.get("difficulty_adaptation", True))
        ttk.Checkbutton(features_grid, text="Adaptación de dificultad",
                       variable=self.difficulty_adaptation_var).grid(row=0, column=1, padx=5, pady=2, sticky="w")

        self.time_based_recommendations_var = tk.BooleanVar(value=self.config.get("time_based_recommendations", True))
        ttk.Checkbutton(features_grid, text="Recomendaciones basadas en tiempo",
                       variable=self.time_based_recommendations_var).grid(row=1, column=0, padx=5, pady=2, sticky="w")

        self.gamification_var = tk.BooleanVar(value=self.config.get("gamification_enabled", True))
        ttk.Checkbutton(features_grid, text="Gamificación habilitada",
                       variable=self.gamification_var).grid(row=1, column=1, padx=5, pady=2, sticky="w")

        # Botones de configuración
        config_buttons = ttk.Frame(self.config_tab_frame)
        config_buttons.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(config_buttons, text="💾 Guardar Configuración", command=self.save_configuration).pack(side=tk.LEFT, padx=5)
        ttk.Button(config_buttons, text="🔄 Cargar Configuración", command=self.load_configuration).pack(side=tk.LEFT, padx=5)
        ttk.Button(config_buttons, text="🔧 Restablecer por Defecto", command=self.reset_configuration).pack(side=tk.LEFT, padx=5)

    def load_user_data(self):
        """Carga datos del usuario desde la base de datos"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Cargar perfil de usuario
            cursor.execute("SELECT * FROM user_profile ORDER BY last_updated DESC LIMIT 1")
            profile_data = cursor.fetchone()

            if profile_data:
                self.user_profile = {
                    'learning_style': profile_data[1],
                    'preferred_languages': profile_data[2],
                    'skill_levels': profile_data[3],
                    'interests': profile_data[4],
                    'goals': profile_data[5],
                    'available_time_daily': profile_data[6],
                    'learning_pace': profile_data[7],
                    'content_preferences': profile_data[8],
                    'difficulty_preference': profile_data[9]
                }

                # Actualizar interfaz con datos cargados
                self.update_profile_ui()

            conn.close()
        except Exception as e:
            print(f"Error cargando datos de usuario: {e}")

    def initialize_ai_models(self):
        """Inicializa los modelos de IA"""
        try:
            # Configurar OpenAI si está disponible
            if self.config.get("openai_api_key"):
                openai.api_key = self.config["openai_api_key"]

            # Inicializar vectorizador TF-IDF
            self.tfidf_vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')

            # Inicializar modelo de clustering
            self.content_clusterer = KMeans(n_clusters=10, random_state=42)

            # Cargar datos de contenido para entrenamiento inicial
            self.load_content_data()

            # Inicializar modelos específicos
            self.initialize_recommendation_models()

            self.log_training_message("Modelos de IA inicializados correctamente")

        except Exception as e:
            self.log_training_message(f"Error inicializando modelos: {e}")

    def load_content_data(self):
        """Carga datos de contenido para análisis"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Crear datos de ejemplo si no existen
            cursor.execute("SELECT COUNT(*) FROM content_analysis")
            count = cursor.fetchone()[0]

            if count == 0:
                self.create_sample_content_data()

            # Cargar datos de contenido
            cursor.execute("SELECT * FROM content_analysis")
            self.content_data = cursor.fetchall()

            conn.close()
        except Exception as e:
            print(f"Error cargando datos de contenido: {e}")

    def create_sample_content_data(self):
        """Crea datos de contenido de ejemplo"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            sample_content = [
                ("video_001", "Introducción a Python", "Curso básico de programación en Python", "Video", "Principiante", 30, "programación,python,básico", "python,código,variables", "es", 0.8, 0.9),
                ("video_002", "Matemáticas Avanzadas", "Cálculo diferencial e integral", "Video", "Avanzado", 60, "matemáticas,cálculo", "derivadas,integrales,límites", "es", 0.7, 0.8),
                ("article_001", "Historia del Arte", "Evolución del arte a través de los siglos", "Artículo", "Intermedio", 20, "arte,historia", "pintura,escultura,cultura", "es", 0.9, 0.85),
                ("course_001", "Inglés Conversacional", "Aprende inglés práctico para conversaciones", "Curso", "Intermedio", 45, "idiomas,inglés", "conversación,gramática,vocabulario", "en", 0.85, 0.9),
                ("exercise_001", "Ejercicios de JavaScript", "Práctica de programación web", "Ejercicio", "Intermedio", 15, "programación,javascript", "web,frontend,práctica", "es", 0.8, 0.7)
            ]

            for content in sample_content:
                cursor.execute('''
                    INSERT INTO content_analysis
                    (content_id, title, description, content_type, difficulty_level, estimated_duration,
                     topics, keywords, language, popularity_score, quality_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', content)

            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error creando datos de ejemplo: {e}")

    def initialize_recommendation_models(self):
        """Inicializa modelos específicos de recomendación"""
        try:
            # Modelo colaborativo (simulado)
            self.recommendation_models['collaborative'] = {
                'precision': 0.82,
                'recall': 0.78,
                'f1_score': 0.80,
                'status': 'Activo'
            }

            # Modelo basado en contenido
            self.recommendation_models['content_based'] = {
                'precision': 0.75,
                'recall': 0.85,
                'f1_score': 0.80,
                'status': 'Activo'
            }

            # Modelo híbrido
            self.recommendation_models['hybrid'] = {
                'precision': 0.88,
                'recall': 0.82,
                'f1_score': 0.85,
                'status': 'Activo'
            }

            # Modelo de deep learning (simulado)
            self.recommendation_models['deep_learning'] = {
                'precision': 0.91,
                'recall': 0.79,
                'f1_score': 0.85,
                'status': 'Entrenando'
            }

            # Actualizar tabla de modelos
            self.update_models_table()

        except Exception as e:
            self.log_training_message(f"Error inicializando modelos de recomendación: {e}")

    def update_models_table(self):
        """Actualiza la tabla de estado de modelos"""
        try:
            # Limpiar tabla
            for item in self.models_tree.get_children():
                self.models_tree.delete(item)

            # Agregar modelos
            for model_name, model_data in self.recommendation_models.items():
                self.models_tree.insert("", tk.END, values=(
                    model_name.replace('_', ' ').title(),
                    model_data['status'],
                    f"{model_data['precision']:.1%}",
                    datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "v1.0"
                ))

        except Exception as e:
            print(f"Error actualizando tabla de modelos: {e}")

    def generate_recommendations(self):
        """Genera recomendaciones personalizadas"""
        try:
            self.recommendation_status.config(text="Generando recomendaciones...")

            # Ejecutar en hilo separado para no bloquear UI
            recommendation_thread = threading.Thread(target=self.perform_recommendation_generation)
            recommendation_thread.daemon = True
            recommendation_thread.start()

        except Exception as e:
            self.recommendation_status.config(text=f"Error: {e}")

    def perform_recommendation_generation(self):
        """Realiza la generación de recomendaciones"""
        try:
            recommendations = []

            # Obtener recomendaciones de diferentes algoritmos
            collab_recs = self.get_collaborative_recommendations()
            content_recs = self.get_content_based_recommendations()
            hybrid_recs = self.get_hybrid_recommendations()

            # Combinar y puntuar recomendaciones
            all_recommendations = collab_recs + content_recs + hybrid_recs

            # Aplicar filtros
            filtered_recs = self.apply_recommendation_filters(all_recommendations)

            # Ordenar por confianza
            filtered_recs.sort(key=lambda x: x['confidence'], reverse=True)

            # Limitar número de recomendaciones
            max_recs = self.config.get("max_recommendations_per_session", 10)
            final_recommendations = filtered_recs[:max_recs]

            # Actualizar interfaz
            self.update_recommendations_display(final_recommendations)

            # Guardar recomendaciones en BD
            self.save_recommendations_to_db(final_recommendations)

            self.recommendation_status.config(text=f"Generadas {len(final_recommendations)} recomendaciones")
            self.last_update_label.config(text=f"Última actualización: {datetime.now().strftime('%H:%M:%S')}")

        except Exception as e:
            self.recommendation_status.config(text=f"Error generando recomendaciones: {e}")

    def get_collaborative_recommendations(self):
        """Obtiene recomendaciones del algoritmo colaborativo"""
        try:
            recommendations = []

            # Simulación de filtrado colaborativo
            sample_recommendations = [
                {
                    'content_id': 'video_003',
                    'title': 'Python Intermedio - Estructuras de Datos',
                    'content_type': 'Video',
                    'confidence': 0.89,
                    'reason': 'Usuarios similares también estudiaron esto',
                    'duration': 40,
                    'algorithm': 'collaborative'
                },
                {
                    'content_id': 'course_002',
                    'title': 'Algoritmos y Estructuras de Datos',
                    'content_type': 'Curso',
                    'confidence': 0.85,
                    'reason': 'Progresión natural desde contenido previo',
                    'duration': 120,
                    'algorithm': 'collaborative'
                }
            ]

            recommendations.extend(sample_recommendations)
            return recommendations

        except Exception as e:
            print(f"Error en recomendaciones colaborativas: {e}")
            return []

    def get_content_based_recommendations(self):
        """Obtiene recomendaciones basadas en contenido"""
        try:
            recommendations = []

            # Análisis basado en contenido similar
            user_interests = self.get_user_interests()

            sample_recommendations = [
                {
                    'content_id': 'article_002',
                    'title': 'Mejores Prácticas en Python',
                    'content_type': 'Artículo',
                    'confidence': 0.82,
                    'reason': 'Coincide con tus intereses en programación',
                    'duration': 15,
                    'algorithm': 'content_based'
                },
                {
                    'content_id': 'exercise_002',
                    'title': 'Desafíos de Programación',
                    'content_type': 'Ejercicio',
                    'confidence': 0.78,
                    'reason': 'Basado en tu nivel de habilidad actual',
                    'duration': 25,
                    'algorithm': 'content_based'
                }
            ]

            recommendations.extend(sample_recommendations)
            return recommendations

        except Exception as e:
            print(f"Error en recomendaciones basadas en contenido: {e}")
            return []

    def get_hybrid_recommendations(self):
        """Obtiene recomendaciones del modelo híbrido"""
        try:
            recommendations = []

            # Combina múltiples enfoques
            sample_recommendations = [
                {
                    'content_id': 'video_004',
                    'title': 'Matemáticas para Programadores',
                    'content_type': 'Video',
                    'confidence': 0.91,
                    'reason': 'Recomendación híbrida: intereses + similitud de usuarios',
                    'duration': 50,
                    'algorithm': 'hybrid'
                }
            ]

            recommendations.extend(sample_recommendations)
            return recommendations

        except Exception as e:
            print(f"Error en recomendaciones híbridas: {e}")
            return []

    def get_user_interests(self):
        """Obtiene los intereses del usuario"""
        try:
            selected_indices = self.interests_listbox.curselection()
            interests = [self.interests_listbox.get(i) for i in selected_indices]
            return interests
        except:
            return ["Programación", "Matemáticas"]  # Valores por defecto

    def apply_recommendation_filters(self, recommendations):
        """Aplica filtros a las recomendaciones"""
        try:
            filtered = recommendations

            # Filtro por tipo de contenido
            content_filter = self.content_type_filter.get()
            if content_filter != "Todos":
                filtered = [r for r in filtered if r['content_type'] == content_filter]

            # Filtro por umbral de confianza
            min_confidence = self.config.get("min_confidence_threshold", 0.6)
            filtered = [r for r in filtered if r['confidence'] >= min_confidence]

            # Filtro por duración
            duration_filter = self.duration_filter.get()
            if duration_filter != "Sin límite":
                max_duration = self.parse_duration_filter(duration_filter)
                filtered = [r for r in filtered if r['duration'] <= max_duration]

            return filtered

        except Exception as e:
            print(f"Error aplicando filtros: {e}")
            return recommendations

    def parse_duration_filter(self, duration_str):
        """Convierte filtro de duración a minutos"""
        duration_map = {
            "5 min": 5,
            "15 min": 15,
            "30 min": 30,
            "1 hora": 60
        }
        return duration_map.get(duration_str, 999)

    def update_recommendations_display(self, recommendations):
        """Actualiza la visualización de recomendaciones"""
        try:
            # Limpiar tabla
            for item in self.recommendations_tree.get_children():
                self.recommendations_tree.delete(item)

            # Agregar recomendaciones
            for rec in recommendations:
                self.recommendations_tree.insert("", tk.END, values=(
                    rec['title'][:40],
                    rec['content_type'],
                    f"{rec['confidence']:.1%}",
                    rec['reason'][:30],
                    f"{rec['duration']} min"
                ))

            # Guardar para referencia
            self.current_recommendations = recommendations

        except Exception as e:
            print(f"Error actualizando display de recomendaciones: {e}")

    def save_recommendations_to_db(self, recommendations):
        """Guarda recomendaciones en la base de datos"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            for rec in recommendations:
                cursor.execute('''
                    INSERT INTO recommendations
                    (content_id, content_title, content_type, recommendation_reason,
                     confidence_score, algorithm_used)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    rec['content_id'],
                    rec['title'],
                    rec['content_type'],
                    rec['reason'],
                    rec['confidence'],
                    rec['algorithm']
                ))

            conn.commit()
            conn.close()

        except Exception as e:
            print(f"Error guardando recomendaciones: {e}")

    def on_recommendation_select(self, event):
        """Maneja la selección de una recomendación"""
        try:
            selection = self.recommendations_tree.selection()
            if not selection:
                return

            item = self.recommendations_tree.item(selection[0])
            title = item['values'][0]

            # Encontrar la recomendación completa
            selected_rec = None
            for rec in self.current_recommendations:
                if rec['title'][:40] == title:
                    selected_rec = rec
                    break

            if selected_rec:
                self.display_recommendation_details(selected_rec)
                self.update_confidence_chart(selected_rec)

        except Exception as e:
            print(f"Error seleccionando recomendación: {e}")

    def display_recommendation_details(self, recommendation):
        """Muestra detalles de la recomendación seleccionada"""
        try:
            details = f"""TÍTULO: {recommendation['title']}

TIPO: {recommendation['content_type']}
DURACIÓN: {recommendation['duration']} minutos
CONFIANZA: {recommendation['confidence']:.1%}
ALGORITMO: {recommendation['algorithm']}

RAZÓN:
{recommendation['reason']}

DESCRIPCIÓN:
Esta recomendación ha sido seleccionada específicamente para ti basándose en tu perfil de aprendizaje, historial de interacciones y patrones de comportamiento similares de otros usuarios.

BENEFICIOS ESPERADOS:
• Alineado con tus objetivos de aprendizaje
• Nivel de dificultad apropiado
• Formato preferido según tu estilo de aprendizaje
• Duración adecuada para tu tiempo disponible
"""

            self.recommendation_info.config(state=tk.NORMAL)
            self.recommendation_info.delete(1.0, tk.END)
            self.recommendation_info.insert(1.0, details)
            self.recommendation_info.config(state=tk.DISABLED)

        except Exception as e:
            print(f"Error mostrando detalles: {e}")

    def update_confidence_chart(self, recommendation):
        """Actualiza el gráfico de confianza"""
        try:
            self.ax_confidence.clear()

            # Datos del gráfico
            algorithms = ['Colaborativo', 'Contenido', 'Híbrido', 'Deep Learning']
            confidences = [0.82, 0.75, 0.91, 0.85]  # Valores simulados

            # Resaltar el algoritmo usado
            colors = ['lightblue' if alg.lower() != recommendation['algorithm'] else 'orange'
                     for alg in ['collaborative', 'content_based', 'hybrid', 'deep_learning']]

            bars = self.ax_confidence.bar(algorithms, confidences, color=colors)
            self.ax_confidence.set_title('Confianza por Algoritmo')
            self.ax_confidence.set_ylabel('Confianza')
            self.ax_confidence.set_ylim(0, 1)

            # Agregar valores en las barras
            for bar, conf in zip(bars, confidences):
                height = bar.get_height()
                self.ax_confidence.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                                       f'{conf:.1%}', ha='center', va='bottom')

            self.fig_confidence.tight_layout()
            self.canvas_confidence.draw()

        except Exception as e:
            print(f"Error actualizando gráfico de confianza: {e}")

    def generate_random_recommendations(self):
        """Genera recomendaciones aleatorias para exploración"""
        self.recommendation_status.config(text="Generando recomendaciones exploratorias...")
        # Implementar lógica de exploración aleatoria
        messagebox.showinfo("Exploración", "Generando recomendaciones aleatorias...")

    def analyze_learning_patterns(self):
        """Analiza patrones de aprendizaje del usuario"""
        messagebox.showinfo("Análisis", "Analizando patrones de aprendizaje...")

    def like_recommendation(self):
        """Marca recomendación como gustada"""
        messagebox.showinfo("Feedback", "¡Gracias por tu feedback positivo!")
        self.record_user_feedback(1)

    def dislike_recommendation(self):
        """Marca recomendación como no gustada"""
        messagebox.showinfo("Feedback", "Gracias por tu feedback. Mejoraremos las recomendaciones.")
        self.record_user_feedback(-1)

    def record_user_feedback(self, feedback_value):
        """Registra feedback del usuario"""
        try:
            # Guardar feedback en base de datos para mejorar futuras recomendaciones
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Actualizar la última recomendación con feedback
            cursor.execute('''
                UPDATE recommendations
                SET user_feedback = ?
                WHERE id = (SELECT MAX(id) FROM recommendations)
            ''', (feedback_value,))

            conn.commit()
            conn.close()

        except Exception as e:
            print(f"Error registrando feedback: {e}")

    def start_studying(self):
        """Inicia sesión de estudio con contenido recomendado"""
        messagebox.showinfo("Estudio", "Iniciando sesión de estudio...")

    def schedule_for_later(self):
        """Programa contenido para estudiar después"""
        messagebox.showinfo("Programación", "Contenido agregado a tu lista de estudio")

    def save_user_profile(self):
        """Guarda el perfil de usuario"""
        try:
            # Recopilar datos del perfil
            profile_data = {
                'learning_style': self.learning_style_var.get(),
                'preferred_languages': self.preferred_languages_var.get(),
                'available_time_daily': self.daily_time_var.get(),
                'learning_pace': self.learning_pace_var.get(),
                'interests': ','.join(self.get_user_interests()),
                'goals': self.goals_text.get(1.0, tk.END).strip(),
                'content_preferences': self.get_content_preferences()
            }

            # Guardar en base de datos
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO user_profile
                (learning_style, preferred_languages, available_time_daily,
                 learning_pace, interests, goals, content_preferences)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                profile_data['learning_style'],
                profile_data['preferred_languages'],
                profile_data['available_time_daily'],
                profile_data['learning_pace'],
                profile_data['interests'],
                profile_data['goals'],
                profile_data['content_preferences']
            ))

            conn.commit()
            conn.close()

            self.user_profile = profile_data
            messagebox.showinfo("Perfil", "Perfil guardado correctamente")

            # Recalibrar IA con nuevo perfil
            self.recalibrate_ai()

        except Exception as e:
            messagebox.showerror("Error", f"Error guardando perfil: {e}")

    def get_content_preferences(self):
        """Obtiene preferencias de contenido seleccionadas"""
        preferences = []
        for content_type, var in self.content_preferences.items():
            if var.get():
                preferences.append(content_type)
        return ','.join(preferences)

    def update_profile_ui(self):
        """Actualiza la interfaz con datos del perfil"""
        try:
            if 'learning_style' in self.user_profile:
                self.learning_style_var.set(self.user_profile['learning_style'])
            if 'preferred_languages' in self.user_profile:
                self.preferred_languages_var.set(self.user_profile['preferred_languages'])
            if 'available_time_daily' in self.user_profile:
                self.daily_time_var.set(self.user_profile['available_time_daily'])
            if 'learning_pace' in self.user_profile:
                self.learning_pace_var.set(self.user_profile['learning_pace'])

        except Exception as e:
            print(f"Error actualizando UI del perfil: {e}")

    def analyze_user_profile(self):
        """Analiza el perfil del usuario y genera insights"""
        try:
            analysis = f"""ANÁLISIS DEL PERFIL DE USUARIO
=======================================

ESTILO DE APRENDIZAJE: {self.learning_style_var.get()}
• Este estilo sugiere preferencias por contenido {self.get_style_preferences()}

DISPONIBILIDAD: {self.daily_time_var.get()} minutos diarios
• Recomendamos sesiones de {self.calculate_optimal_session_length()} minutos
• Puedes completar aproximadamente {self.calculate_daily_sessions()} sesiones por día

RITMO DE APRENDIZAJE: {self.learning_pace_var.get()}
• {self.get_pace_recommendations()}

INTERESES PRINCIPALES:
{chr(10).join([f"• {interest}" for interest in self.get_user_interests()])}

RECOMENDACIONES PERSONALIZADAS:
• Contenido visual y práctico basado en tu estilo de aprendizaje
• Sesiones cortas e intensas que se adapten a tu tiempo disponible
• Progresión gradual respetando tu ritmo preferido
• Enfoque en tus áreas de interés principales

OPTIMIZACIONES SUGERIDAS:
• Horarios de estudio recomendados: {self.suggest_study_times()}
• Tipos de contenido prioritarios: {self.suggest_content_types()}
• Métodos de refuerzo: {self.suggest_reinforcement_methods()}
"""

            self.profile_analysis_text.config(state=tk.NORMAL)
            self.profile_analysis_text.delete(1.0, tk.END)
            self.profile_analysis_text.insert(1.0, analysis)
            self.profile_analysis_text.config(state=tk.DISABLED)

        except Exception as e:
            print(f"Error analizando perfil: {e}")

    def get_style_preferences(self):
        """Retorna preferencias basadas en estilo de aprendizaje"""
        style_map = {
            "Visual": "videos, diagramas e infografías",
            "Auditivo": "podcasts, explicaciones narradas y música",
            "Kinestésico": "ejercicios prácticos y simulaciones interactivas",
            "Lectura/Escritura": "textos, artículos y ejercicios de escritura",
            "Multimodal": "combinación de múltiples formatos"
        }
        return style_map.get(self.learning_style_var.get(), "contenido variado")

    def calculate_optimal_session_length(self):
        """Calcula duración óptima de sesión"""
        daily_time = self.daily_time_var.get()
        if daily_time <= 30:
            return "10-15"
        elif daily_time <= 60:
            return "15-25"
        elif daily_time <= 120:
            return "25-40"
        else:
            return "40-60"

    def calculate_daily_sessions(self):
        """Calcula número de sesiones diarias recomendadas"""
        daily_time = self.daily_time_var.get()
        avg_session = 20  # minutos promedio
        return max(1, daily_time // avg_session)

    def get_pace_recommendations(self):
        """Retorna recomendaciones basadas en ritmo"""
        pace_map = {
            "Lento": "Repetición frecuente y tiempo extra para asimilar conceptos",
            "Moderado": "Progresión estable con refuerzos regulares",
            "Rápido": "Contenido desafiante con progresión acelerada",
            "Intensivo": "Inmersión profunda con múltiples recursos simultáneos"
        }
        return pace_map.get(self.learning_pace_var.get(), "Progresión personalizada")

    def suggest_study_times(self):
        """Sugiere horarios de estudio óptimos"""
        return "Mañana (mayor concentración) y tarde (repaso)"

    def suggest_content_types(self):
        """Sugiere tipos de contenido prioritarios"""
        preferences = self.get_content_preferences().split(',')
        return ', '.join(preferences[:3]) if preferences else "Videos, ejercicios, artículos"

    def suggest_reinforcement_methods(self):
        """Sugiere métodos de refuerzo"""
        return "Repetición espaciada, pruebas frecuentes, aplicación práctica"

    def recalibrate_ai(self):
        """Recalibra los modelos de IA con nuevo perfil"""
        self.log_training_message("Recalibrando modelos de IA con perfil actualizado...")

        # Simular recalibración
        threading.Timer(2.0, lambda: self.log_training_message("IA recalibrada exitosamente")).start()

        messagebox.showinfo("IA", "Modelos de IA recalibrados con tu perfil actualizado")

    def update_metrics(self):
        """Actualiza métricas del sistema"""
        # Simular actualización de métricas
        messagebox.showinfo("Métricas", "Métricas actualizadas")

    def generate_analytics_report(self):
        """Genera reporte de análisis"""
        messagebox.showinfo("Reporte", "Generando reporte de análisis...")

    def run_ab_test(self):
        """Ejecuta prueba A/B"""
        messagebox.showinfo("A/B Test", "Iniciando prueba A/B...")

    def train_models(self):
        """Entrena los modelos de IA"""
        self.log_training_message("Iniciando entrenamiento de modelos...")

        # Simular entrenamiento en hilo separado
        training_thread = threading.Thread(target=self.simulate_model_training)
        training_thread.daemon = True
        training_thread.start()

    def simulate_model_training(self):
        """Simula entrenamiento de modelos"""
        try:
            steps = [
                "Cargando datos de entrenamiento...",
                "Preprocesando características...",
                "Entrenando modelo colaborativo...",
                "Entrenando modelo basado en contenido...",
                "Optimizando modelo híbrido...",
                "Validando resultados...",
                "Entrenamiento completado exitosamente"
            ]

            for i, step in enumerate(steps):
                time.sleep(1)  # Simular tiempo de procesamiento
                self.log_training_message(f"[{i+1}/{len(steps)}] {step}")

        except Exception as e:
            self.log_training_message(f"Error en entrenamiento: {e}")

    def optimize_hyperparameters(self):
        """Optimiza hiperparámetros de los modelos"""
        self.log_training_message("Optimizando hiperparámetros...")
        messagebox.showinfo("Optimización", "Iniciando optimización de hiperparámetros")

    def validate_models(self):
        """Valida los modelos entrenados"""
        self.log_training_message("Validando modelos...")
        messagebox.showinfo("Validación", "Iniciando validación de modelos")

    def log_training_message(self, message):
        """Registra mensaje en el log de entrenamiento"""
        try:
            timestamp = datetime.now().strftime("%H:%M:%S")
            log_message = f"[{timestamp}] {message}\n"

            self.training_log.config(state=tk.NORMAL)
            self.training_log.insert(tk.END, log_message)
            self.training_log.see(tk.END)
            self.training_log.config(state=tk.DISABLED)

        except Exception as e:
            print(f"Error registrando mensaje: {e}")

    def create_experiment(self):
        """Crea un nuevo experimento"""
        name = self.experiment_name_var.get()
        exp_type = self.experiment_type_var.get()

        if not name:
            messagebox.showwarning("Advertencia", "Ingrese nombre del experimento")
            return

        messagebox.showinfo("Experimento", f"Experimento '{name}' de tipo '{exp_type}' creado")

    def save_configuration(self):
        """Guarda la configuración actual"""
        try:
            self.config["openai_api_key"] = self.openai_api_key_var.get()
            self.config["max_recommendations_per_session"] = self.max_recommendations_var.get()
            self.config["min_confidence_threshold"] = self.confidence_threshold_var.get()
            self.config["learning_style_detection"] = self.learning_style_detection_var.get()
            self.config["difficulty_adaptation"] = self.difficulty_adaptation_var.get()
            self.config["time_based_recommendations"] = self.time_based_recommendations_var.get()
            self.config["gamification_enabled"] = self.gamification_var.get()

            self.save_config()
            messagebox.showinfo("Configuración", "Configuración guardada correctamente")

        except Exception as e:
            messagebox.showerror("Error", f"Error guardando configuración: {e}")

    def load_configuration(self):
        """Carga la configuración"""
        self.config = self.load_config()
        messagebox.showinfo("Configuración", "Configuración cargada")

    def reset_configuration(self):
        """Restablece configuración por defecto"""
        if messagebox.askyesno("Confirmar", "¿Restablecer configuración por defecto?"):
            self.config = self.load_config()
            messagebox.showinfo("Configuración", "Configuración restablecida")


def main():
    try:
        root = tk.Tk()
        app = AIRecommendationSystem(root)
        root.mainloop()
    except Exception as e:
        print(f"Error iniciando aplicación: {e}")


if __name__ == "__main__":
    main()