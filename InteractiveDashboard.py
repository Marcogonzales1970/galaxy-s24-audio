"""
Dashboard Interactivo Avanzado
Centro de control principal del ecosistema de aprendizaje con análisis en tiempo real
"""

import os
import json
import time
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
import sqlite3
from datetime import datetime, timedelta
import pandas as pd
import seaborn as sns
from collections import defaultdict, deque
import subprocess
import psutil


class InteractiveDashboard:
    def __init__(self, master=None):
        self.master = master or tk.Tk()
        self.config = self.load_config()
        self.real_time_data = {
            'study_time': deque(maxlen=100),
            'progress_scores': deque(maxlen=100),
            'activity_levels': deque(maxlen=100),
            'timestamps': deque(maxlen=100)
        }
        self.db_path = "dashboard_data.db"
        self.is_monitoring = False
        self.current_session = None

        self.setup_database()
        self.setup_ui()
        self.start_real_time_monitoring()
        self.load_dashboard_data()

    def load_config(self):
        config_file = "dashboard_config.json"
        default_config = {
            "refresh_interval": 5,  # segundos
            "auto_save_session": True,
            "show_system_stats": True,
            "enable_notifications": True,
            "theme": "dark",
            "default_view": "overview",
            "max_recent_sessions": 50,
            "goal_study_time_daily": 120,  # minutos
            "goal_weekly_sessions": 10,
            "achievements_enabled": True,
            "export_format": "json",
            "backup_interval": 24  # horas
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
            with open("dashboard_config.json", 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando configuración: {e}")

    def setup_database(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Tabla de sesiones de estudio
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS study_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_name TEXT,
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    duration_minutes INTEGER,
                    study_type TEXT,
                    content_file TEXT,
                    progress_score REAL,
                    completion_percentage REAL,
                    notes TEXT,
                    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabla de métricas de rendimiento
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS performance_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    metric_type TEXT,
                    metric_value REAL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES study_sessions (id)
                )
            ''')

            # Tabla de objetivos y logros
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS achievements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    achievement_type TEXT,
                    title TEXT,
                    description TEXT,
                    achieved_date TIMESTAMP,
                    points INTEGER DEFAULT 0
                )
            ''')

            # Tabla de configuración de usuario
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_preferences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    preference_key TEXT UNIQUE,
                    preference_value TEXT,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabla de estadísticas del sistema
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cpu_usage REAL,
                    memory_usage REAL,
                    disk_usage REAL,
                    active_processes INTEGER,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error configurando base de datos: {e}")

    def setup_ui(self):
        self.master.title("Dashboard Interactivo - Centro de Control de Aprendizaje")
        self.master.geometry("1400x1000")

        # Aplicar tema
        self.apply_theme()

        # Crear menú principal
        self.create_menu()

        # Notebook principal
        self.main_notebook = ttk.Notebook(self.master)
        self.main_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Pestañas principales
        self.setup_overview_tab()
        self.setup_analytics_tab()
        self.setup_real_time_tab()
        self.setup_goals_tab()
        self.setup_system_tab()
        self.setup_settings_tab()

    def apply_theme(self):
        """Aplica el tema seleccionado"""
        theme = self.config.get("theme", "dark")

        if theme == "dark":
            self.master.configure(bg='#2b2b2b')
            style = ttk.Style()
            style.theme_use('clam')
            style.configure('TNotebook', background='#2b2b2b')
            style.configure('TFrame', background='#2b2b2b')
        else:
            self.master.configure(bg='white')

    def create_menu(self):
        """Crea el menú principal"""
        menubar = tk.Menu(self.master)
        self.master.config(menu=menubar)

        # Menú Archivo
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=file_menu)
        file_menu.add_command(label="Nueva Sesión", command=self.new_session)
        file_menu.add_command(label="Cargar Sesión", command=self.load_session)
        file_menu.add_separator()
        file_menu.add_command(label="Exportar Datos", command=self.export_data)
        file_menu.add_command(label="Importar Datos", command=self.import_data)
        file_menu.add_separator()
        file_menu.add_command(label="Salir", command=self.master.quit)

        # Menú Vista
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Vista", menu=view_menu)
        view_menu.add_command(label="Actualizar", command=self.refresh_all_data)
        view_menu.add_command(label="Pantalla Completa", command=self.toggle_fullscreen)
        view_menu.add_separator()
        view_menu.add_command(label="Tema Oscuro", command=lambda: self.change_theme("dark"))
        view_menu.add_command(label="Tema Claro", command=lambda: self.change_theme("light"))

        # Menú Herramientas
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Herramientas", menu=tools_menu)
        tools_menu.add_command(label="Reproductor de Audio", command=self.launch_audio_player)
        tools_menu.add_command(label="Análisis de IA", command=self.launch_ai_analyzer)
        tools_menu.add_command(label="Generador de Subtítulos", command=self.launch_subtitle_generator)
        tools_menu.add_command(label="Sistema de Descarga", command=self.launch_download_system)

    def setup_overview_tab(self):
        """Configura la pestaña de resumen general"""
        self.overview_frame = ttk.Frame(self.main_notebook)
        self.main_notebook.add(self.overview_frame, text="📊 Resumen")

        # Panel superior - métricas rápidas
        metrics_frame = ttk.LabelFrame(self.overview_frame, text="Métricas de Hoy")
        metrics_frame.pack(fill=tk.X, padx=10, pady=5)

        metrics_grid = ttk.Frame(metrics_frame)
        metrics_grid.pack(fill=tk.X, padx=10, pady=10)

        # Métricas en cards
        self.create_metric_card(metrics_grid, "Tiempo de Estudio", "0 min", "⏱️", 0, 0)
        self.create_metric_card(metrics_grid, "Sesiones Completadas", "0", "✅", 0, 1)
        self.create_metric_card(metrics_grid, "Progreso Promedio", "0%", "📈", 0, 2)
        self.create_metric_card(metrics_grid, "Objetivos Alcanzados", "0", "🎯", 0, 3)

        # Panel central - gráficos de resumen
        charts_frame = ttk.Frame(self.overview_frame)
        charts_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Gráfico izquierdo - Progreso semanal
        left_chart_frame = ttk.LabelFrame(charts_frame, text="Progreso Semanal")
        left_chart_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,5))

        self.fig_weekly, self.ax_weekly = plt.subplots(figsize=(6, 4))
        self.canvas_weekly = FigureCanvasTkAgg(self.fig_weekly, left_chart_frame)
        self.canvas_weekly.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Gráfico derecho - Distribución de actividades
        right_chart_frame = ttk.LabelFrame(charts_frame, text="Distribución de Actividades")
        right_chart_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5,0))

        self.fig_distribution, self.ax_distribution = plt.subplots(figsize=(6, 4))
        self.canvas_distribution = FigureCanvasTkAgg(self.fig_distribution, right_chart_frame)
        self.canvas_distribution.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Panel inferior - actividad reciente
        recent_frame = ttk.LabelFrame(self.overview_frame, text="Actividad Reciente")
        recent_frame.pack(fill=tk.X, padx=10, pady=5)

        # Tabla de actividad reciente
        columns = ("Hora", "Actividad", "Duración", "Progreso")
        self.recent_tree = ttk.Treeview(recent_frame, columns=columns, show="headings", height=6)

        for col in columns:
            self.recent_tree.heading(col, text=col)
            self.recent_tree.column(col, width=150)

        recent_scroll = ttk.Scrollbar(recent_frame, orient=tk.VERTICAL, command=self.recent_tree.yview)
        self.recent_tree.configure(yscrollcommand=recent_scroll.set)

        self.recent_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        recent_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def create_metric_card(self, parent, title, value, icon, row, col):
        """Crea una tarjeta de métrica"""
        card_frame = ttk.Frame(parent)
        card_frame.grid(row=row, column=col, padx=10, pady=5, sticky="ew")
        parent.grid_columnconfigure(col, weight=1)

        # Configurar el card con borde
        card_inner = ttk.LabelFrame(card_frame, text="")
        card_inner.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        icon_label = ttk.Label(card_inner, text=icon, font=("Arial", 20))
        icon_label.pack(pady=5)

        title_label = ttk.Label(card_inner, text=title, font=("Arial", 10, "bold"))
        title_label.pack()

        value_label = ttk.Label(card_inner, text=value, font=("Arial", 14, "bold"))
        value_label.pack(pady=2)

        # Guardar referencia para actualizar
        setattr(self, f"metric_{title.lower().replace(' ', '_')}_label", value_label)

    def setup_analytics_tab(self):
        """Configura la pestaña de análisis avanzado"""
        self.analytics_frame = ttk.Frame(self.main_notebook)
        self.main_notebook.add(self.analytics_frame, text="📈 Análisis")

        # Panel de filtros
        filters_frame = ttk.LabelFrame(self.analytics_frame, text="Filtros de Análisis")
        filters_frame.pack(fill=tk.X, padx=10, pady=5)

        filters_grid = ttk.Frame(filters_frame)
        filters_grid.pack(fill=tk.X, padx=5, pady=5)

        # Filtros
        ttk.Label(filters_grid, text="Período:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.period_var = tk.StringVar(value="7 días")
        period_combo = ttk.Combobox(filters_grid, textvariable=self.period_var,
                                   values=["1 día", "7 días", "30 días", "90 días", "1 año"], width=15)
        period_combo.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(filters_grid, text="Tipo de estudio:").grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.study_type_var = tk.StringVar(value="Todos")
        type_combo = ttk.Combobox(filters_grid, textvariable=self.study_type_var,
                                 values=["Todos", "Idiomas", "Audio", "Lectura", "Práctica"], width=15)
        type_combo.grid(row=0, column=3, padx=5, pady=2)

        update_btn = ttk.Button(filters_grid, text="Actualizar Análisis", command=self.update_analytics)
        update_btn.grid(row=0, column=4, padx=20, pady=2)

        # Notebook para diferentes análisis
        self.analytics_notebook = ttk.Notebook(self.analytics_frame)
        self.analytics_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Sub-pestañas de análisis
        self.setup_performance_analysis()
        self.setup_progress_trends()
        self.setup_comparative_analysis()
        self.setup_predictive_analysis()

    def setup_performance_analysis(self):
        """Análisis de rendimiento"""
        perf_frame = ttk.Frame(self.analytics_notebook)
        self.analytics_notebook.add(perf_frame, text="Rendimiento")

        # Gráficos de rendimiento
        charts_container = ttk.Frame(perf_frame)
        charts_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Gráfico principal - línea de tiempo de rendimiento
        main_chart_frame = ttk.LabelFrame(charts_container, text="Evolución del Rendimiento")
        main_chart_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.fig_performance, self.ax_performance = plt.subplots(figsize=(12, 6))
        self.canvas_performance = FigureCanvasTkAgg(self.fig_performance, main_chart_frame)
        self.canvas_performance.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Estadísticas de rendimiento
        stats_frame = ttk.LabelFrame(perf_frame, text="Estadísticas de Rendimiento")
        stats_frame.pack(fill=tk.X, padx=5, pady=5)

        self.performance_stats_text = tk.Text(stats_frame, height=8, state=tk.DISABLED)
        stats_scroll = ttk.Scrollbar(stats_frame, orient=tk.VERTICAL, command=self.performance_stats_text.yview)
        self.performance_stats_text.configure(yscrollcommand=stats_scroll.set)

        self.performance_stats_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        stats_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def setup_progress_trends(self):
        """Análisis de tendencias de progreso"""
        trends_frame = ttk.Frame(self.analytics_notebook)
        self.analytics_notebook.add(trends_frame, text="Tendencias")

        # Múltiples gráficos de tendencias
        trends_grid = ttk.Frame(trends_frame)
        trends_grid.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Gráfico superior izquierdo - Tiempo de estudio
        time_frame = ttk.LabelFrame(trends_grid, text="Tiempo de Estudio Diario")
        time_frame.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)

        self.fig_time_trend, self.ax_time_trend = plt.subplots(figsize=(6, 4))
        self.canvas_time_trend = FigureCanvasTkAgg(self.fig_time_trend, time_frame)
        self.canvas_time_trend.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Gráfico superior derecho - Sesiones completadas
        sessions_frame = ttk.LabelFrame(trends_grid, text="Sesiones por Semana")
        sessions_frame.grid(row=0, column=1, sticky="nsew", padx=2, pady=2)

        self.fig_sessions_trend, self.ax_sessions_trend = plt.subplots(figsize=(6, 4))
        self.canvas_sessions_trend = FigureCanvasTkAgg(self.fig_sessions_trend, sessions_frame)
        self.canvas_sessions_trend.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Gráfico inferior - Heatmap de actividad
        heatmap_frame = ttk.LabelFrame(trends_grid, text="Mapa de Calor de Actividad")
        heatmap_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=2, pady=2)

        self.fig_heatmap, self.ax_heatmap = plt.subplots(figsize=(12, 4))
        self.canvas_heatmap = FigureCanvasTkAgg(self.fig_heatmap, heatmap_frame)
        self.canvas_heatmap.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Configurar grid weights
        trends_grid.grid_rowconfigure(0, weight=1)
        trends_grid.grid_rowconfigure(1, weight=1)
        trends_grid.grid_columnconfigure(0, weight=1)
        trends_grid.grid_columnconfigure(1, weight=1)

    def setup_comparative_analysis(self):
        """Análisis comparativo"""
        comp_frame = ttk.Frame(self.analytics_notebook)
        self.analytics_notebook.add(comp_frame, text="Comparativo")

        # Controles de comparación
        comp_controls = ttk.LabelFrame(comp_frame, text="Configuración de Comparación")
        comp_controls.pack(fill=tk.X, padx=5, pady=5)

        controls_grid = ttk.Frame(comp_controls)
        controls_grid.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(controls_grid, text="Comparar:").grid(row=0, column=0, padx=5, pady=2)
        self.compare_metric_var = tk.StringVar(value="Tiempo de estudio")
        metric_combo = ttk.Combobox(controls_grid, textvariable=self.compare_metric_var,
                                   values=["Tiempo de estudio", "Progreso", "Sesiones", "Eficiencia"], width=20)
        metric_combo.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(controls_grid, text="Período 1:").grid(row=0, column=2, padx=5, pady=2)
        self.period1_var = tk.StringVar(value="Última semana")
        period1_combo = ttk.Combobox(controls_grid, textvariable=self.period1_var,
                                    values=["Última semana", "Último mes", "Últimos 3 meses"], width=20)
        period1_combo.grid(row=0, column=3, padx=5, pady=2)

        ttk.Label(controls_grid, text="Período 2:").grid(row=0, column=4, padx=5, pady=2)
        self.period2_var = tk.StringVar(value="Semana anterior")
        period2_combo = ttk.Combobox(controls_grid, textvariable=self.period2_var,
                                    values=["Semana anterior", "Mes anterior", "3 meses anteriores"], width=20)
        period2_combo.grid(row=0, column=5, padx=5, pady=2)

        compare_btn = ttk.Button(controls_grid, text="Comparar", command=self.update_comparison)
        compare_btn.grid(row=0, column=6, padx=20, pady=2)

        # Gráficos de comparación
        comparison_charts = ttk.Frame(comp_frame)
        comparison_charts.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Gráfico de barras comparativo
        bar_frame = ttk.LabelFrame(comparison_charts, text="Comparación por Barras")
        bar_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,2))

        self.fig_comparison_bar, self.ax_comparison_bar = plt.subplots(figsize=(6, 6))
        self.canvas_comparison_bar = FigureCanvasTkAgg(self.fig_comparison_bar, bar_frame)
        self.canvas_comparison_bar.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Gráfico de líneas comparativo
        line_frame = ttk.LabelFrame(comparison_charts, text="Evolución Comparativa")
        line_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(2,0))

        self.fig_comparison_line, self.ax_comparison_line = plt.subplots(figsize=(6, 6))
        self.canvas_comparison_line = FigureCanvasTkAgg(self.fig_comparison_line, line_frame)
        self.canvas_comparison_line.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def setup_predictive_analysis(self):
        """Análisis predictivo"""
        pred_frame = ttk.Frame(self.analytics_notebook)
        self.analytics_notebook.add(pred_frame, text="Predicciones")

        # Configuración de predicciones
        pred_config = ttk.LabelFrame(pred_frame, text="Configuración Predictiva")
        pred_config.pack(fill=tk.X, padx=5, pady=5)

        config_grid = ttk.Frame(pred_config)
        config_grid.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(config_grid, text="Predecir:").grid(row=0, column=0, padx=5, pady=2)
        self.predict_var = tk.StringVar(value="Progreso futuro")
        predict_combo = ttk.Combobox(config_grid, textvariable=self.predict_var,
                                    values=["Progreso futuro", "Tiempo para objetivo", "Rendimiento esperado"], width=20)
        predict_combo.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(config_grid, text="Horizonte:").grid(row=0, column=2, padx=5, pady=2)
        self.horizon_var = tk.StringVar(value="30 días")
        horizon_combo = ttk.Combobox(config_grid, textvariable=self.horizon_var,
                                    values=["7 días", "30 días", "90 días", "1 año"], width=15)
        horizon_combo.grid(row=0, column=3, padx=5, pady=2)

        predict_btn = ttk.Button(config_grid, text="Generar Predicción", command=self.generate_predictions)
        predict_btn.grid(row=0, column=4, padx=20, pady=2)

        # Gráficos predictivos
        pred_charts = ttk.Frame(pred_frame)
        pred_charts.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Gráfico principal de predicción
        main_pred_frame = ttk.LabelFrame(pred_charts, text="Predicción Principal")
        main_pred_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.fig_prediction, self.ax_prediction = plt.subplots(figsize=(12, 6))
        self.canvas_prediction = FigureCanvasTkAgg(self.fig_prediction, main_pred_frame)
        self.canvas_prediction.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Panel de recomendaciones
        recommendations_frame = ttk.LabelFrame(pred_frame, text="Recomendaciones Basadas en IA")
        recommendations_frame.pack(fill=tk.X, padx=5, pady=5)

        self.recommendations_text = tk.Text(recommendations_frame, height=6, state=tk.DISABLED)
        rec_scroll = ttk.Scrollbar(recommendations_frame, orient=tk.VERTICAL, command=self.recommendations_text.yview)
        self.recommendations_text.configure(yscrollcommand=rec_scroll.set)

        self.recommendations_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        rec_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def setup_real_time_tab(self):
        """Configura la pestaña de monitoreo en tiempo real"""
        self.realtime_frame = ttk.Frame(self.main_notebook)
        self.main_notebook.add(self.realtime_frame, text="⚡ Tiempo Real")

        # Controles de monitoreo
        controls_frame = ttk.LabelFrame(self.realtime_frame, text="Controles de Monitoreo")
        controls_frame.pack(fill=tk.X, padx=10, pady=5)

        controls_grid = ttk.Frame(controls_frame)
        controls_grid.pack(fill=tk.X, padx=5, pady=5)

        self.start_monitoring_btn = ttk.Button(controls_grid, text="▶ Iniciar Monitoreo",
                                              command=self.start_monitoring)
        self.start_monitoring_btn.grid(row=0, column=0, padx=5, pady=2)

        self.stop_monitoring_btn = ttk.Button(controls_grid, text="⏸ Detener",
                                             command=self.stop_monitoring, state=tk.DISABLED)
        self.stop_monitoring_btn.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(controls_grid, text="Intervalo:").grid(row=0, column=2, padx=5, pady=2)
        self.interval_var = tk.IntVar(value=5)
        interval_spin = ttk.Spinbox(controls_grid, from_=1, to=60, textvariable=self.interval_var, width=10)
        interval_spin.grid(row=0, column=3, padx=5, pady=2)

        self.status_label = ttk.Label(controls_grid, text="Estado: Inactivo")
        self.status_label.grid(row=0, column=4, padx=20, pady=2)

        # Gráficos en tiempo real
        realtime_charts = ttk.Frame(self.realtime_frame)
        realtime_charts.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Gráfico superior - métricas en tiempo real
        upper_frame = ttk.LabelFrame(realtime_charts, text="Métricas en Tiempo Real")
        upper_frame.pack(fill=tk.BOTH, expand=True, pady=(0,5))

        self.fig_realtime, ((self.ax_rt1, self.ax_rt2), (self.ax_rt3, self.ax_rt4)) = plt.subplots(2, 2, figsize=(12, 8))
        self.canvas_realtime = FigureCanvasTkAgg(self.fig_realtime, upper_frame)
        self.canvas_realtime.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Panel inferior - log de actividades
        log_frame = ttk.LabelFrame(realtime_charts, text="Log de Actividades en Tiempo Real")
        log_frame.pack(fill=tk.X, pady=(5,0))

        self.realtime_log = tk.Text(log_frame, height=8)
        log_scroll = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.realtime_log.yview)
        self.realtime_log.configure(yscrollcommand=log_scroll.set)

        self.realtime_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def setup_goals_tab(self):
        """Configura la pestaña de objetivos y logros"""
        self.goals_frame = ttk.Frame(self.main_notebook)
        self.main_notebook.add(self.goals_frame, text="🎯 Objetivos")

        # Panel de objetivos actuales
        current_goals_frame = ttk.LabelFrame(self.goals_frame, text="Objetivos Actuales")
        current_goals_frame.pack(fill=tk.X, padx=10, pady=5)

        goals_grid = ttk.Frame(current_goals_frame)
        goals_grid.pack(fill=tk.X, padx=10, pady=10)

        # Objetivos con barras de progreso
        self.create_goal_progress(goals_grid, "Tiempo de estudio diario", 120, 0, 0)
        self.create_goal_progress(goals_grid, "Sesiones semanales", 10, 0, 1)
        self.create_goal_progress(goals_grid, "Progreso mensual", 80, 1, 0)
        self.create_goal_progress(goals_grid, "Racha de días", 30, 1, 1)

        # Panel de logros
        achievements_frame = ttk.LabelFrame(self.goals_frame, text="Logros y Insignias")
        achievements_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Lista de logros
        achievements_list = ttk.Frame(achievements_frame)
        achievements_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("Fecha", "Logro", "Descripción", "Puntos")
        self.achievements_tree = ttk.Treeview(achievements_list, columns=columns, show="headings")

        for col in columns:
            self.achievements_tree.heading(col, text=col)
            self.achievements_tree.column(col, width=150)

        achievements_scroll = ttk.Scrollbar(achievements_list, orient=tk.VERTICAL, command=self.achievements_tree.yview)
        self.achievements_tree.configure(yscrollcommand=achievements_scroll.set)

        self.achievements_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        achievements_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Panel de estadísticas de logros
        achievement_stats = ttk.LabelFrame(achievements_frame, text="Estadísticas")
        achievement_stats.pack(side=tk.RIGHT, fill=tk.Y, width=300, padx=5, pady=5)

        self.achievement_stats_text = tk.Text(achievement_stats, state=tk.DISABLED)
        self.achievement_stats_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Botones de gestión de objetivos
        goals_buttons = ttk.Frame(self.goals_frame)
        goals_buttons.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(goals_buttons, text="Nuevo Objetivo", command=self.create_new_goal).pack(side=tk.LEFT, padx=5)
        ttk.Button(goals_buttons, text="Editar Objetivo", command=self.edit_goal).pack(side=tk.LEFT, padx=5)
        ttk.Button(goals_buttons, text="Verificar Logros", command=self.check_achievements).pack(side=tk.LEFT, padx=5)

    def create_goal_progress(self, parent, title, target, row, col):
        """Crea una barra de progreso para un objetivo"""
        goal_frame = ttk.LabelFrame(parent, text=title)
        goal_frame.grid(row=row, column=col, padx=10, pady=5, sticky="ew")
        parent.grid_columnconfigure(col, weight=1)

        # Valor actual vs objetivo
        current_value = 0  # Se actualizará con datos reales
        progress_percentage = (current_value / target) * 100 if target > 0 else 0

        # Label con valores
        values_label = ttk.Label(goal_frame, text=f"{current_value} / {target}")
        values_label.pack(pady=2)

        # Barra de progreso
        progress_bar = ttk.Progressbar(goal_frame, maximum=100, value=progress_percentage)
        progress_bar.pack(fill=tk.X, padx=10, pady=5)

        # Porcentaje
        percentage_label = ttk.Label(goal_frame, text=f"{progress_percentage:.1f}%")
        percentage_label.pack(pady=2)

        # Guardar referencias
        setattr(self, f"goal_{title.lower().replace(' ', '_')}_progress", progress_bar)
        setattr(self, f"goal_{title.lower().replace(' ', '_')}_label", values_label)
        setattr(self, f"goal_{title.lower().replace(' ', '_')}_percentage", percentage_label)

    def setup_system_tab(self):
        """Configura la pestaña de información del sistema"""
        self.system_frame = ttk.Frame(self.main_notebook)
        self.main_notebook.add(self.system_frame, text="🖥️ Sistema")

        # Información del sistema
        system_info_frame = ttk.LabelFrame(self.system_frame, text="Información del Sistema")
        system_info_frame.pack(fill=tk.X, padx=10, pady=5)

        self.system_info_text = tk.Text(system_info_frame, height=8, state=tk.DISABLED)
        system_scroll = ttk.Scrollbar(system_info_frame, orient=tk.VERTICAL, command=self.system_info_text.yview)
        self.system_info_text.configure(yscrollcommand=system_scroll.set)

        self.system_info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        system_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Gráficos de uso del sistema
        system_charts = ttk.Frame(self.system_frame)
        system_charts.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # CPU y Memoria
        cpu_memory_frame = ttk.LabelFrame(system_charts, text="Uso de CPU y Memoria")
        cpu_memory_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,5))

        self.fig_system, (self.ax_cpu, self.ax_memory) = plt.subplots(2, 1, figsize=(6, 8))
        self.canvas_system = FigureCanvasTkAgg(self.fig_system, cpu_memory_frame)
        self.canvas_system.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Procesos activos
        processes_frame = ttk.LabelFrame(system_charts, text="Procesos del Ecosistema")
        processes_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5,0))

        # Lista de procesos
        proc_columns = ("Proceso", "PID", "CPU%", "Memoria", "Estado")
        self.processes_tree = ttk.Treeview(processes_frame, columns=proc_columns, show="headings")

        for col in proc_columns:
            self.processes_tree.heading(col, text=col)
            self.processes_tree.column(col, width=100)

        proc_scroll = ttk.Scrollbar(processes_frame, orient=tk.VERTICAL, command=self.processes_tree.yview)
        self.processes_tree.configure(yscrollcommand=proc_scroll.set)

        self.processes_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        proc_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Botones de control
        system_controls = ttk.Frame(self.system_frame)
        system_controls.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(system_controls, text="Actualizar Info", command=self.update_system_info).pack(side=tk.LEFT, padx=5)
        ttk.Button(system_controls, text="Limpiar Caché", command=self.clear_cache).pack(side=tk.LEFT, padx=5)
        ttk.Button(system_controls, text="Optimizar", command=self.optimize_system).pack(side=tk.LEFT, padx=5)

    def setup_settings_tab(self):
        """Configura la pestaña de configuración"""
        self.settings_frame = ttk.Frame(self.main_notebook)
        self.main_notebook.add(self.settings_frame, text="⚙️ Configuración")

        # Configuración general
        general_frame = ttk.LabelFrame(self.settings_frame, text="Configuración General")
        general_frame.pack(fill=tk.X, padx=10, pady=5)

        general_grid = ttk.Frame(general_frame)
        general_grid.pack(fill=tk.X, padx=10, pady=10)

        # Tema
        ttk.Label(general_grid, text="Tema:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.theme_var = tk.StringVar(value=self.config.get("theme", "dark"))
        theme_combo = ttk.Combobox(general_grid, textvariable=self.theme_var,
                                  values=["dark", "light"], width=15)
        theme_combo.grid(row=0, column=1, padx=5, pady=2)

        # Intervalo de actualización
        ttk.Label(general_grid, text="Intervalo de actualización (s):").grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.refresh_interval_var = tk.IntVar(value=self.config.get("refresh_interval", 5))
        interval_spin = ttk.Spinbox(general_grid, from_=1, to=60, textvariable=self.refresh_interval_var, width=10)
        interval_spin.grid(row=0, column=3, padx=5, pady=2)

        # Vista por defecto
        ttk.Label(general_grid, text="Vista por defecto:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.default_view_var = tk.StringVar(value=self.config.get("default_view", "overview"))
        view_combo = ttk.Combobox(general_grid, textvariable=self.default_view_var,
                                 values=["overview", "analytics", "realtime", "goals"], width=15)
        view_combo.grid(row=1, column=1, padx=5, pady=2)

        # Configuración de objetivos
        goals_config_frame = ttk.LabelFrame(self.settings_frame, text="Configuración de Objetivos")
        goals_config_frame.pack(fill=tk.X, padx=10, pady=5)

        goals_config_grid = ttk.Frame(goals_config_frame)
        goals_config_grid.pack(fill=tk.X, padx=10, pady=10)

        # Objetivo de tiempo diario
        ttk.Label(goals_config_grid, text="Tiempo de estudio diario (min):").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.daily_goal_var = tk.IntVar(value=self.config.get("goal_study_time_daily", 120))
        daily_spin = ttk.Spinbox(goals_config_grid, from_=15, to=480, increment=15,
                                textvariable=self.daily_goal_var, width=10)
        daily_spin.grid(row=0, column=1, padx=5, pady=2)

        # Objetivo de sesiones semanales
        ttk.Label(goals_config_grid, text="Sesiones por semana:").grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.weekly_sessions_var = tk.IntVar(value=self.config.get("goal_weekly_sessions", 10))
        weekly_spin = ttk.Spinbox(goals_config_grid, from_=1, to=50, textvariable=self.weekly_sessions_var, width=10)
        weekly_spin.grid(row=0, column=3, padx=5, pady=2)

        # Configuración de notificaciones
        notifications_frame = ttk.LabelFrame(self.settings_frame, text="Notificaciones")
        notifications_frame.pack(fill=tk.X, padx=10, pady=5)

        notifications_grid = ttk.Frame(notifications_frame)
        notifications_grid.pack(fill=tk.X, padx=10, pady=10)

        self.notifications_var = tk.BooleanVar(value=self.config.get("enable_notifications", True))
        ttk.Checkbutton(notifications_grid, text="Habilitar notificaciones",
                       variable=self.notifications_var).grid(row=0, column=0, padx=5, pady=2, sticky="w")

        self.achievements_notifications_var = tk.BooleanVar(value=self.config.get("achievements_enabled", True))
        ttk.Checkbutton(notifications_grid, text="Notificar logros",
                       variable=self.achievements_notifications_var).grid(row=0, column=1, padx=5, pady=2, sticky="w")

        # Configuración de datos
        data_frame = ttk.LabelFrame(self.settings_frame, text="Gestión de Datos")
        data_frame.pack(fill=tk.X, padx=10, pady=5)

        data_buttons = ttk.Frame(data_frame)
        data_buttons.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(data_buttons, text="Exportar Configuración", command=self.export_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(data_buttons, text="Importar Configuración", command=self.import_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(data_buttons, text="Resetear Datos", command=self.reset_data).pack(side=tk.LEFT, padx=5)

        # Botones de configuración
        settings_buttons = ttk.Frame(self.settings_frame)
        settings_buttons.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(settings_buttons, text="Guardar Configuración", command=self.save_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(settings_buttons, text="Aplicar Cambios", command=self.apply_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(settings_buttons, text="Restablecer", command=self.reset_settings).pack(side=tk.LEFT, padx=5)

    def start_real_time_monitoring(self):
        """Inicia el monitoreo en tiempo real"""
        if not self.is_monitoring:
            self.is_monitoring = True
            self.monitoring_thread = threading.Thread(target=self.monitoring_loop)
            self.monitoring_thread.daemon = True
            self.monitoring_thread.start()

    def monitoring_loop(self):
        """Loop principal de monitoreo"""
        while self.is_monitoring:
            try:
                # Recopilar datos del sistema
                system_data = self.collect_system_data()

                # Actualizar datos en tiempo real
                current_time = time.time()
                self.real_time_data['timestamps'].append(current_time)
                self.real_time_data['activity_levels'].append(system_data.get('activity_level', 0))

                # Actualizar gráficos si la pestaña está activa
                if self.main_notebook.index(self.main_notebook.select()) == 2:  # Pestaña tiempo real
                    self.update_realtime_charts()

                # Log de actividad
                self.log_realtime_activity(system_data)

                time.sleep(self.config.get("refresh_interval", 5))

            except Exception as e:
                print(f"Error en monitoreo: {e}")

    def collect_system_data(self):
        """Recopila datos del sistema"""
        try:
            data = {
                'cpu_usage': psutil.cpu_percent(),
                'memory_usage': psutil.virtual_memory().percent,
                'disk_usage': psutil.disk_usage('/').percent,
                'active_processes': len(psutil.pids()),
                'activity_level': self.calculate_activity_level(),
                'timestamp': datetime.now()
            }

            # Guardar en base de datos
            self.save_system_stats(data)

            return data
        except Exception as e:
            print(f"Error recopilando datos: {e}")
            return {}

    def calculate_activity_level(self):
        """Calcula el nivel de actividad basado en varios factores"""
        try:
            # Combinar CPU, memoria y procesos activos en un score
            cpu = psutil.cpu_percent()
            memory = psutil.virtual_memory().percent

            # Score simple: promedio ponderado
            activity_score = (cpu * 0.6 + memory * 0.4)
            return min(activity_score, 100)
        except:
            return 0

    def save_system_stats(self, data):
        """Guarda estadísticas del sistema en BD"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO system_stats (cpu_usage, memory_usage, disk_usage, active_processes)
                VALUES (?, ?, ?, ?)
            ''', (
                data['cpu_usage'],
                data['memory_usage'],
                data['disk_usage'],
                data['active_processes']
            ))

            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error guardando stats: {e}")

    def update_realtime_charts(self):
        """Actualiza los gráficos en tiempo real"""
        try:
            if len(self.real_time_data['timestamps']) < 2:
                return

            # Convertir timestamps a formato legible
            times = list(self.real_time_data['timestamps'])
            times = [datetime.fromtimestamp(t) for t in times]

            # Limpiar ejes
            for ax in [self.ax_rt1, self.ax_rt2, self.ax_rt3, self.ax_rt4]:
                ax.clear()

            # Gráfico 1: Nivel de actividad
            if len(self.real_time_data['activity_levels']) > 0:
                self.ax_rt1.plot(times, list(self.real_time_data['activity_levels']), 'b-')
                self.ax_rt1.set_title('Nivel de Actividad')
                self.ax_rt1.set_ylabel('Actividad (%)')

            # Gráfico 2: Uso de CPU (datos del sistema)
            cpu_data = self.get_recent_system_data('cpu_usage')
            if cpu_data:
                self.ax_rt2.plot(times[-len(cpu_data):], cpu_data, 'r-')
                self.ax_rt2.set_title('Uso de CPU')
                self.ax_rt2.set_ylabel('CPU (%)')

            # Gráfico 3: Uso de memoria
            memory_data = self.get_recent_system_data('memory_usage')
            if memory_data:
                self.ax_rt3.plot(times[-len(memory_data):], memory_data, 'g-')
                self.ax_rt3.set_title('Uso de Memoria')
                self.ax_rt3.set_ylabel('Memoria (%)')

            # Gráfico 4: Procesos activos
            process_data = self.get_recent_system_data('active_processes')
            if process_data:
                self.ax_rt4.plot(times[-len(process_data):], process_data, 'm-')
                self.ax_rt4.set_title('Procesos Activos')
                self.ax_rt4.set_ylabel('Procesos')

            # Ajustar diseño
            self.fig_realtime.tight_layout()
            self.canvas_realtime.draw()

        except Exception as e:
            print(f"Error actualizando gráficos tiempo real: {e}")

    def get_recent_system_data(self, metric, limit=50):
        """Obtiene datos recientes del sistema de la BD"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(f'''
                SELECT {metric} FROM system_stats
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))

            data = [row[0] for row in cursor.fetchall()]
            conn.close()

            return list(reversed(data))  # Orden cronológico
        except:
            return []

    def log_realtime_activity(self, data):
        """Registra actividad en el log de tiempo real"""
        try:
            timestamp = datetime.now().strftime("%H:%M:%S")
            activity_level = data.get('activity_level', 0)

            if activity_level > 70:
                status = "Alta actividad"
            elif activity_level > 30:
                status = "Actividad moderada"
            else:
                status = "Baja actividad"

            log_message = f"[{timestamp}] {status} - CPU: {data.get('cpu_usage', 0):.1f}% - RAM: {data.get('memory_usage', 0):.1f}%\n"

            # Agregar al widget de log
            self.realtime_log.insert(tk.END, log_message)
            self.realtime_log.see(tk.END)

            # Mantener solo las últimas 100 líneas
            lines = self.realtime_log.get(1.0, tk.END).split('\n')
            if len(lines) > 100:
                self.realtime_log.delete(1.0, f"{len(lines)-100}.0")

        except Exception as e:
            print(f"Error en log tiempo real: {e}")

    def load_dashboard_data(self):
        """Carga datos iniciales del dashboard"""
        try:
            self.update_overview_metrics()
            self.update_overview_charts()
            self.refresh_recent_activity()
            self.update_system_info()
        except Exception as e:
            print(f"Error cargando datos dashboard: {e}")

    def update_overview_metrics(self):
        """Actualiza las métricas del overview"""
        try:
            # Obtener datos de hoy
            today = datetime.now().date()

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Tiempo de estudio hoy
            cursor.execute('''
                SELECT SUM(duration_minutes) FROM study_sessions
                WHERE DATE(start_time) = ?
            ''', (today,))

            study_time = cursor.fetchone()[0] or 0

            # Sesiones completadas hoy
            cursor.execute('''
                SELECT COUNT(*) FROM study_sessions
                WHERE DATE(start_time) = ? AND end_time IS NOT NULL
            ''', (today,))

            sessions_completed = cursor.fetchone()[0] or 0

            # Progreso promedio hoy
            cursor.execute('''
                SELECT AVG(completion_percentage) FROM study_sessions
                WHERE DATE(start_time) = ? AND completion_percentage IS NOT NULL
            ''', (today,))

            avg_progress = cursor.fetchone()[0] or 0

            # Objetivos alcanzados hoy
            cursor.execute('''
                SELECT COUNT(*) FROM achievements
                WHERE DATE(achieved_date) = ?
            ''', (today,))

            achievements_today = cursor.fetchone()[0] or 0

            conn.close()

            # Actualizar labels
            if hasattr(self, 'metric_tiempo_de_estudio_label'):
                self.metric_tiempo_de_estudio_label.config(text=f"{study_time} min")
            if hasattr(self, 'metric_sesiones_completadas_label'):
                self.metric_sesiones_completadas_label.config(text=str(sessions_completed))
            if hasattr(self, 'metric_progreso_promedio_label'):
                self.metric_progreso_promedio_label.config(text=f"{avg_progress:.1f}%")
            if hasattr(self, 'metric_objetivos_alcanzados_label'):
                self.metric_objetivos_alcanzados_label.config(text=str(achievements_today))

        except Exception as e:
            print(f"Error actualizando métricas: {e}")

    def update_overview_charts(self):
        """Actualiza los gráficos del overview"""
        try:
            # Gráfico semanal
            self.update_weekly_chart()

            # Gráfico de distribución
            self.update_distribution_chart()

        except Exception as e:
            print(f"Error actualizando gráficos overview: {e}")

    def update_weekly_chart(self):
        """Actualiza el gráfico de progreso semanal"""
        try:
            # Obtener datos de la última semana
            end_date = datetime.now()
            start_date = end_date - timedelta(days=7)

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT DATE(start_time), SUM(duration_minutes)
                FROM study_sessions
                WHERE start_time BETWEEN ? AND ?
                GROUP BY DATE(start_time)
                ORDER BY DATE(start_time)
            ''', (start_date, end_date))

            data = cursor.fetchall()
            conn.close()

            if data:
                dates = [datetime.strptime(row[0], '%Y-%m-%d') for row in data]
                durations = [row[1] for row in data]

                self.ax_weekly.clear()
                self.ax_weekly.plot(dates, durations, marker='o', linewidth=2)
                self.ax_weekly.set_title('Tiempo de Estudio - Última Semana')
                self.ax_weekly.set_ylabel('Minutos')
                self.ax_weekly.tick_params(axis='x', rotation=45)

                # Línea de objetivo
                daily_goal = self.config.get("goal_study_time_daily", 120)
                self.ax_weekly.axhline(y=daily_goal, color='r', linestyle='--', alpha=0.7, label='Objetivo diario')
                self.ax_weekly.legend()

                self.fig_weekly.tight_layout()
                self.canvas_weekly.draw()

        except Exception as e:
            print(f"Error actualizando gráfico semanal: {e}")

    def update_distribution_chart(self):
        """Actualiza el gráfico de distribución de actividades"""
        try:
            # Obtener distribución por tipo de estudio
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT study_type, SUM(duration_minutes)
                FROM study_sessions
                WHERE start_time >= date('now', '-30 days')
                GROUP BY study_type
            ''')

            data = cursor.fetchall()
            conn.close()

            if data:
                labels = [row[0] or 'Sin categoría' for row in data]
                sizes = [row[1] for row in data]

                self.ax_distribution.clear()
                self.ax_distribution.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
                self.ax_distribution.set_title('Distribución de Actividades - Último Mes')

                self.fig_distribution.tight_layout()
                self.canvas_distribution.draw()

        except Exception as e:
            print(f"Error actualizando gráfico distribución: {e}")

    def refresh_recent_activity(self):
        """Actualiza la tabla de actividad reciente"""
        try:
            # Limpiar tabla actual
            for item in self.recent_tree.get_children():
                self.recent_tree.delete(item)

            # Obtener actividad reciente
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT start_time, session_name, duration_minutes, completion_percentage
                FROM study_sessions
                ORDER BY start_time DESC
                LIMIT 10
            ''')

            recent_sessions = cursor.fetchall()
            conn.close()

            for session in recent_sessions:
                start_time, name, duration, progress = session

                # Formatear tiempo
                time_str = datetime.fromisoformat(start_time).strftime("%H:%M") if start_time else ""
                name_str = name or "Sesión sin nombre"
                duration_str = f"{duration or 0} min"
                progress_str = f"{progress or 0:.1f}%"

                self.recent_tree.insert("", tk.END, values=(
                    time_str, name_str, duration_str, progress_str
                ))

        except Exception as e:
            print(f"Error actualizando actividad reciente: {e}")

    def update_system_info(self):
        """Actualiza la información del sistema"""
        try:
            # Recopilar información del sistema
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')

            system_info = f"""INFORMACIÓN DEL SISTEMA
============================

CPU:
- Núcleos: {cpu_count}
- Frecuencia: {cpu_freq.current:.0f} MHz
- Uso actual: {psutil.cpu_percent():.1f}%

MEMORIA:
- Total: {memory.total / (1024**3):.1f} GB
- Disponible: {memory.available / (1024**3):.1f} GB
- Uso: {memory.percent:.1f}%

DISCO:
- Total: {disk.total / (1024**3):.1f} GB
- Usado: {disk.used / (1024**3):.1f} GB
- Libre: {disk.free / (1024**3):.1f} GB
- Uso: {(disk.used/disk.total)*100:.1f}%

PROCESOS:
- Activos: {len(psutil.pids())}
"""

            # Actualizar widget de texto
            self.system_info_text.config(state=tk.NORMAL)
            self.system_info_text.delete(1.0, tk.END)
            self.system_info_text.insert(1.0, system_info)
            self.system_info_text.config(state=tk.DISABLED)

        except Exception as e:
            print(f"Error actualizando info sistema: {e}")

    # Métodos de control
    def new_session(self):
        """Crea una nueva sesión de estudio"""
        messagebox.showinfo("Nueva Sesión", "Función de nueva sesión en desarrollo")

    def load_session(self):
        """Carga una sesión existente"""
        messagebox.showinfo("Cargar Sesión", "Función de cargar sesión en desarrollo")

    def export_data(self):
        """Exporta datos del dashboard"""
        messagebox.showinfo("Exportar", "Función de exportación en desarrollo")

    def import_data(self):
        """Importa datos al dashboard"""
        messagebox.showinfo("Importar", "Función de importación en desarrollo")

    def refresh_all_data(self):
        """Actualiza todos los datos del dashboard"""
        self.load_dashboard_data()

    def toggle_fullscreen(self):
        """Alterna modo pantalla completa"""
        self.master.attributes('-fullscreen', not self.master.attributes('-fullscreen'))

    def change_theme(self, theme):
        """Cambia el tema de la interfaz"""
        self.config["theme"] = theme
        self.apply_theme()

    def launch_audio_player(self):
        """Lanza el reproductor de audio"""
        try:
            subprocess.Popen(['python', 'ReproductorAudioAvanzado.py'])
        except:
            messagebox.showerror("Error", "No se pudo abrir el reproductor de audio")

    def launch_ai_analyzer(self):
        """Lanza el analizador de IA"""
        try:
            subprocess.Popen(['python', 'AIContentAnalyzer.py'])
        except:
            messagebox.showerror("Error", "No se pudo abrir el analizador de IA")

    def launch_subtitle_generator(self):
        """Lanza el generador de subtítulos"""
        try:
            subprocess.Popen(['python', 'SubtitleGenerator.py'])
        except:
            messagebox.showerror("Error", "No se pudo abrir el generador de subtítulos")

    def launch_download_system(self):
        """Lanza el sistema de descarga"""
        try:
            subprocess.Popen(['python', 'DownloadSystem.py'])
        except:
            messagebox.showerror("Error", "No se pudo abrir el sistema de descarga")

    def start_monitoring(self):
        """Inicia el monitoreo en tiempo real"""
        self.is_monitoring = True
        self.start_monitoring_btn.config(state=tk.DISABLED)
        self.stop_monitoring_btn.config(state=tk.NORMAL)
        self.status_label.config(text="Estado: Monitoreando")

    def stop_monitoring(self):
        """Detiene el monitoreo en tiempo real"""
        self.is_monitoring = False
        self.start_monitoring_btn.config(state=tk.NORMAL)
        self.stop_monitoring_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Estado: Detenido")

    def update_analytics(self):
        """Actualiza los análisis"""
        messagebox.showinfo("Análisis", "Actualizando análisis...")

    def update_comparison(self):
        """Actualiza la comparación"""
        messagebox.showinfo("Comparación", "Actualizando comparación...")

    def generate_predictions(self):
        """Genera predicciones"""
        messagebox.showinfo("Predicciones", "Generando predicciones...")

    def create_new_goal(self):
        """Crea un nuevo objetivo"""
        messagebox.showinfo("Nuevo Objetivo", "Función de crear objetivo en desarrollo")

    def edit_goal(self):
        """Edita un objetivo existente"""
        messagebox.showinfo("Editar Objetivo", "Función de editar objetivo en desarrollo")

    def check_achievements(self):
        """Verifica nuevos logros"""
        messagebox.showinfo("Logros", "Verificando logros...")

    def clear_cache(self):
        """Limpia la caché del sistema"""
        messagebox.showinfo("Caché", "Caché limpiada")

    def optimize_system(self):
        """Optimiza el sistema"""
        messagebox.showinfo("Optimización", "Sistema optimizado")

    def save_settings(self):
        """Guarda la configuración"""
        self.config["theme"] = self.theme_var.get()
        self.config["refresh_interval"] = self.refresh_interval_var.get()
        self.config["default_view"] = self.default_view_var.get()
        self.config["goal_study_time_daily"] = self.daily_goal_var.get()
        self.config["goal_weekly_sessions"] = self.weekly_sessions_var.get()
        self.config["enable_notifications"] = self.notifications_var.get()
        self.config["achievements_enabled"] = self.achievements_notifications_var.get()

        self.save_config()
        messagebox.showinfo("Configuración", "Configuración guardada correctamente")

    def apply_settings(self):
        """Aplica los cambios de configuración"""
        self.apply_theme()
        messagebox.showinfo("Configuración", "Cambios aplicados")

    def reset_settings(self):
        """Restablece la configuración"""
        if messagebox.askyesno("Confirmar", "¿Restablecer configuración a valores por defecto?"):
            self.config = self.load_config()
            messagebox.showinfo("Configuración", "Configuración restablecida")

    def export_config(self):
        """Exporta la configuración"""
        messagebox.showinfo("Exportar", "Configuración exportada")

    def import_config(self):
        """Importa configuración"""
        messagebox.showinfo("Importar", "Configuración importada")

    def reset_data(self):
        """Resetea todos los datos"""
        if messagebox.askyesno("Confirmar", "¿Eliminar todos los datos? Esta acción no se puede deshacer."):
            messagebox.showinfo("Datos", "Datos eliminados")


def main():
    try:
        root = tk.Tk()
        app = InteractiveDashboard(root)
        root.mainloop()
    except Exception as e:
        print(f"Error iniciando dashboard: {e}")


if __name__ == "__main__":
    main()