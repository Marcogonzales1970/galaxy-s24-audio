"""
Sistema de IA para Análisis Automático de Contenido de Audio
Analiza automáticamente contenido educativo y proporciona insights inteligentes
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
from transformers import (
    pipeline, AutoTokenizer, AutoModelForSequenceClassification,
    WhisperProcessor, WhisperForConditionalGeneration
)
from textblob import TextBlob
import openai
from scipy import signal
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sqlite3
from datetime import datetime, timedelta


class AIContentAnalyzer:
    def __init__(self, master=None):
        self.master = master or tk.Tk()
        self.analysis_results = {}
        self.models_loaded = False
        self.config = self.load_config()
        self.db_path = "ai_analysis.db"

        self.setup_database()
        self.setup_ui()
        self.load_ai_models_async()

    def load_config(self):
        config_file = "ai_config.json"
        default_config = {
            "openai_api_key": "",
            "use_whisper": True,
            "use_sentiment_analysis": True,
            "use_content_classification": True,
            "use_difficulty_assessment": True,
            "use_topic_extraction": True,
            "auto_save_results": True,
            "analysis_language": "es",
            "whisper_model": "openai/whisper-base",
            "sentiment_model": "cardiffnlp/twitter-roberta-base-sentiment-latest",
            "classification_model": "microsoft/DialoGPT-medium"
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
            with open("ai_config.json", 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando configuración: {e}")

    def setup_database(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_path TEXT NOT NULL,
                    file_name TEXT NOT NULL,
                    analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    transcription TEXT,
                    sentiment_score REAL,
                    sentiment_label TEXT,
                    difficulty_level TEXT,
                    topics TEXT,
                    key_concepts TEXT,
                    learning_objectives TEXT,
                    recommended_study_time INTEGER,
                    audio_features TEXT,
                    summary TEXT,
                    analysis_metadata TEXT
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS content_insights (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    analysis_id INTEGER,
                    insight_type TEXT,
                    insight_data TEXT,
                    confidence_score REAL,
                    FOREIGN KEY (analysis_id) REFERENCES analyses (id)
                )
            ''')

            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error configurando base de datos: {e}")

    def setup_ui(self):
        self.master.title("IA - Análisis Automático de Contenido")
        self.master.geometry("1000x800")

        # Notebook principal
        self.notebook = ttk.Notebook(self.master)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Pestaña de análisis
        self.analysis_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.analysis_frame, text="Análisis")
        self.setup_analysis_tab()

        # Pestaña de resultados
        self.results_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.results_frame, text="Resultados")
        self.setup_results_tab()

        # Pestaña de configuración
        self.config_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.config_frame, text="Configuración")
        self.setup_config_tab()

        # Pestaña de estadísticas
        self.stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.stats_frame, text="Estadísticas")
        self.setup_stats_tab()

    def setup_analysis_tab(self):
        # Selección de archivo
        file_frame = ttk.LabelFrame(self.analysis_frame, text="Archivo de audio")
        file_frame.pack(fill=tk.X, padx=10, pady=5)

        file_select_frame = ttk.Frame(file_frame)
        file_select_frame.pack(fill=tk.X, padx=5, pady=5)

        self.file_path_var = tk.StringVar()
        file_entry = tk.Entry(file_select_frame, textvariable=self.file_path_var, width=60)
        file_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        browse_btn = ttk.Button(file_select_frame, text="Explorar", command=self.browse_audio_file)
        browse_btn.pack(side=tk.RIGHT, padx=5)

        # Opciones de análisis
        options_frame = ttk.LabelFrame(self.analysis_frame, text="Opciones de análisis")
        options_frame.pack(fill=tk.X, padx=10, pady=5)

        options_grid = ttk.Frame(options_frame)
        options_grid.pack(fill=tk.X, padx=5, pady=5)

        # Columna 1
        col1 = ttk.Frame(options_grid)
        col1.pack(side=tk.LEFT, fill=tk.Y, padx=10)

        self.transcription_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col1, text="Transcripción automática", variable=self.transcription_var).pack(anchor=tk.W)

        self.sentiment_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col1, text="Análisis de sentimientos", variable=self.sentiment_var).pack(anchor=tk.W)

        self.difficulty_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col1, text="Evaluación de dificultad", variable=self.difficulty_var).pack(anchor=tk.W)

        # Columna 2
        col2 = ttk.Frame(options_grid)
        col2.pack(side=tk.LEFT, fill=tk.Y, padx=10)

        self.topics_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col2, text="Extracción de temas", variable=self.topics_var).pack(anchor=tk.W)

        self.concepts_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col2, text="Conceptos clave", variable=self.concepts_var).pack(anchor=tk.W)

        self.audio_features_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col2, text="Características de audio", variable=self.audio_features_var).pack(anchor=tk.W)

        # Columna 3
        col3 = ttk.Frame(options_grid)
        col3.pack(side=tk.LEFT, fill=tk.Y, padx=10)

        self.objectives_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col3, text="Objetivos de aprendizaje", variable=self.objectives_var).pack(anchor=tk.W)

        self.summary_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col3, text="Resumen inteligente", variable=self.summary_var).pack(anchor=tk.W)

        self.recommendations_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(col3, text="Recomendaciones de estudio", variable=self.recommendations_var).pack(anchor=tk.W)

        # Configuración específica
        specific_frame = ttk.Frame(options_frame)
        specific_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(specific_frame, text="Idioma:").pack(side=tk.LEFT)
        self.language_var = tk.StringVar(value="es")
        language_combo = ttk.Combobox(specific_frame, textvariable=self.language_var,
                                     values=["es", "en", "fr", "de", "it", "pt"], width=10)
        language_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(specific_frame, text="Nivel esperado:").pack(side=tk.LEFT, padx=(20,5))
        self.expected_level_var = tk.StringVar(value="auto")
        level_combo = ttk.Combobox(specific_frame, textvariable=self.expected_level_var,
                                  values=["auto", "principiante", "intermedio", "avanzado"], width=15)
        level_combo.pack(side=tk.LEFT, padx=5)

        # Botones de acción
        action_frame = ttk.Frame(self.analysis_frame)
        action_frame.pack(fill=tk.X, padx=10, pady=10)

        analyze_btn = ttk.Button(action_frame, text="Iniciar Análisis", command=self.start_analysis)
        analyze_btn.pack(side=tk.LEFT, padx=5)

        stop_btn = ttk.Button(action_frame, text="Detener", command=self.stop_analysis)
        stop_btn.pack(side=tk.LEFT, padx=5)

        clear_btn = ttk.Button(action_frame, text="Limpiar", command=self.clear_analysis)
        clear_btn.pack(side=tk.LEFT, padx=5)

        save_btn = ttk.Button(action_frame, text="Guardar Resultados", command=self.save_analysis_results)
        save_btn.pack(side=tk.RIGHT, padx=5)

        # Estado y progreso
        status_frame = ttk.LabelFrame(self.analysis_frame, text="Estado del análisis")
        status_frame.pack(fill=tk.X, padx=10, pady=5)

        self.status_label = ttk.Label(status_frame, text="Listo para analizar")
        self.status_label.pack(side=tk.LEFT, padx=5, pady=5)

        self.progress = ttk.Progressbar(status_frame, mode='indeterminate')
        self.progress.pack(side=tk.RIGHT, padx=5, pady=5, fill=tk.X, expand=True)

        # Log de progreso
        log_frame = ttk.LabelFrame(self.analysis_frame, text="Log de análisis")
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.log_text = tk.Text(log_frame, height=10)
        log_scroll = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scroll.set)

        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def setup_results_tab(self):
        # Panel izquierdo - Lista de análisis
        left_frame = ttk.LabelFrame(self.results_frame, text="Análisis realizados")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=5, pady=5)

        # TreeView para lista de análisis
        columns = ("Fecha", "Archivo", "Nivel")
        self.results_tree = ttk.Treeview(left_frame, columns=columns, show="headings", width=300)

        for col in columns:
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=100)

        self.results_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.results_tree.bind('<<TreeviewSelect>>', self.on_result_select)

        # Panel derecho - Detalles del análisis
        right_frame = ttk.Frame(self.results_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Notebook para detalles
        self.details_notebook = ttk.Notebook(right_frame)
        self.details_notebook.pack(fill=tk.BOTH, expand=True)

        # Pestaña de resumen
        summary_tab = ttk.Frame(self.details_notebook)
        self.details_notebook.add(summary_tab, text="Resumen")

        self.summary_text = tk.Text(summary_tab, wrap=tk.WORD, state=tk.DISABLED)
        summary_scroll = ttk.Scrollbar(summary_tab, orient=tk.VERTICAL, command=self.summary_text.yview)
        self.summary_text.configure(yscrollcommand=summary_scroll.set)

        self.summary_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        summary_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Pestaña de transcripción
        transcript_tab = ttk.Frame(self.details_notebook)
        self.details_notebook.add(transcript_tab, text="Transcripción")

        self.transcript_text = tk.Text(transcript_tab, wrap=tk.WORD, state=tk.DISABLED)
        transcript_scroll = ttk.Scrollbar(transcript_tab, orient=tk.VERTICAL, command=self.transcript_text.yview)
        self.transcript_text.configure(yscrollcommand=transcript_scroll.set)

        self.transcript_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        transcript_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Pestaña de insights
        insights_tab = ttk.Frame(self.details_notebook)
        self.details_notebook.add(insights_tab, text="Insights")

        self.insights_text = tk.Text(insights_tab, wrap=tk.WORD, state=tk.DISABLED)
        insights_scroll = ttk.Scrollbar(insights_tab, orient=tk.VERTICAL, command=self.insights_text.yview)
        self.insights_text.configure(yscrollcommand=insights_scroll.set)

        self.insights_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        insights_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Pestaña de visualizaciones
        viz_tab = ttk.Frame(self.details_notebook)
        self.details_notebook.add(viz_tab, text="Visualizaciones")

        self.setup_visualizations(viz_tab)

    def setup_visualizations(self, parent):
        # Frame para gráficos
        self.viz_frame = ttk.Frame(parent)
        self.viz_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Placeholder para matplotlib
        self.fig, ((self.ax1, self.ax2), (self.ax3, self.ax4)) = plt.subplots(2, 2, figsize=(10, 8))
        self.fig.tight_layout()

        self.canvas = FigureCanvasTkAgg(self.fig, self.viz_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def setup_config_tab(self):
        # Configuración de API
        api_frame = ttk.LabelFrame(self.config_frame, text="Configuración de APIs")
        api_frame.pack(fill=tk.X, padx=10, pady=5)

        openai_frame = ttk.Frame(api_frame)
        openai_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(openai_frame, text="OpenAI API Key:").pack(side=tk.LEFT)
        self.openai_key_var = tk.StringVar(value=self.config.get("openai_api_key", ""))
        openai_entry = tk.Entry(openai_frame, textvariable=self.openai_key_var, width=50, show="*")
        openai_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        # Configuración de modelos
        models_frame = ttk.LabelFrame(self.config_frame, text="Configuración de modelos")
        models_frame.pack(fill=tk.X, padx=10, pady=5)

        whisper_frame = ttk.Frame(models_frame)
        whisper_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(whisper_frame, text="Modelo Whisper:").pack(side=tk.LEFT)
        self.whisper_model_var = tk.StringVar(value=self.config.get("whisper_model", "openai/whisper-base"))
        whisper_combo = ttk.Combobox(whisper_frame, textvariable=self.whisper_model_var,
                                    values=["openai/whisper-tiny", "openai/whisper-base",
                                           "openai/whisper-small", "openai/whisper-medium"], width=30)
        whisper_combo.pack(side=tk.LEFT, padx=5)

        # Botones de configuración
        config_action_frame = ttk.Frame(self.config_frame)
        config_action_frame.pack(fill=tk.X, padx=10, pady=10)

        save_config_btn = ttk.Button(config_action_frame, text="Guardar configuración", command=self.save_configuration)
        save_config_btn.pack(side=tk.LEFT, padx=5)

        test_models_btn = ttk.Button(config_action_frame, text="Probar modelos", command=self.test_models)
        test_models_btn.pack(side=tk.LEFT, padx=5)

        reload_models_btn = ttk.Button(config_action_frame, text="Recargar modelos", command=self.reload_models)
        reload_models_btn.pack(side=tk.LEFT, padx=5)

    def setup_stats_tab(self):
        # Estadísticas generales
        stats_frame = ttk.LabelFrame(self.stats_frame, text="Estadísticas de análisis")
        stats_frame.pack(fill=tk.X, padx=10, pady=5)

        self.stats_text = tk.Text(stats_frame, height=15, state=tk.DISABLED)
        stats_scroll = ttk.Scrollbar(stats_frame, orient=tk.VERTICAL, command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scroll.set)

        self.stats_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        stats_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Botones de estadísticas
        stats_action_frame = ttk.Frame(self.stats_frame)
        stats_action_frame.pack(fill=tk.X, padx=10, pady=5)

        refresh_stats_btn = ttk.Button(stats_action_frame, text="Actualizar estadísticas", command=self.refresh_stats)
        refresh_stats_btn.pack(side=tk.LEFT, padx=5)

        export_stats_btn = ttk.Button(stats_action_frame, text="Exportar estadísticas", command=self.export_stats)
        export_stats_btn.pack(side=tk.LEFT, padx=5)

    def load_ai_models_async(self):
        """Carga los modelos de IA en un hilo separado"""
        loading_thread = threading.Thread(target=self.load_ai_models)
        loading_thread.daemon = True
        loading_thread.start()

    def load_ai_models(self):
        try:
            self.log_message("Cargando modelos de IA...")
            self.update_status("Cargando modelos...")

            # Cargar Whisper para transcripción
            if self.config.get("use_whisper", True):
                self.log_message("Cargando modelo Whisper...")
                self.whisper_processor = WhisperProcessor.from_pretrained(self.config.get("whisper_model"))
                self.whisper_model = WhisperForConditionalGeneration.from_pretrained(self.config.get("whisper_model"))

            # Cargar modelo de análisis de sentimientos
            if self.config.get("use_sentiment_analysis", True):
                self.log_message("Cargando modelo de sentimientos...")
                self.sentiment_analyzer = pipeline("sentiment-analysis",
                                                  model=self.config.get("sentiment_model"))

            # Configurar OpenAI si está disponible
            if self.config.get("openai_api_key"):
                openai.api_key = self.config["openai_api_key"]

            self.models_loaded = True
            self.log_message("Modelos cargados exitosamente")
            self.update_status("Modelos cargados - Listo para analizar")

        except Exception as e:
            self.log_message(f"Error cargando modelos: {str(e)}")
            self.update_status("Error cargando modelos")

    def browse_audio_file(self):
        filename = filedialog.askopenfilename(
            filetypes=[
                ("Audio files", "*.mp3 *.wav *.flac *.aac *.ogg *.m4a"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.file_path_var.set(filename)

    def start_analysis(self):
        file_path = self.file_path_var.get()
        if not file_path or not os.path.exists(file_path):
            messagebox.showwarning("Advertencia", "Seleccione un archivo de audio válido")
            return

        if not self.models_loaded:
            messagebox.showwarning("Advertencia", "Los modelos de IA aún se están cargando")
            return

        # Iniciar análisis en hilo separado
        self.analysis_thread = threading.Thread(target=self.perform_analysis, args=(file_path,))
        self.analysis_thread.daemon = True
        self.analysis_thread.start()

        # Iniciar barra de progreso
        self.progress.start()

    def perform_analysis(self, file_path):
        try:
            self.update_status("Analizando audio...")
            self.log_message(f"Iniciando análisis de: {os.path.basename(file_path)}")

            analysis_results = {
                "file_path": file_path,
                "file_name": os.path.basename(file_path),
                "analysis_date": datetime.now().isoformat(),
                "transcription": "",
                "sentiment": {},
                "difficulty": "",
                "topics": [],
                "concepts": [],
                "objectives": [],
                "audio_features": {},
                "summary": "",
                "recommendations": {}
            }

            # 1. Análisis de características de audio
            if self.audio_features_var.get():
                self.log_message("Analizando características de audio...")
                analysis_results["audio_features"] = self.analyze_audio_features(file_path)

            # 2. Transcripción automática
            if self.transcription_var.get():
                self.log_message("Realizando transcripción...")
                analysis_results["transcription"] = self.transcribe_audio(file_path)

            # 3. Análisis de sentimientos
            if self.sentiment_var.get() and analysis_results["transcription"]:
                self.log_message("Analizando sentimientos...")
                analysis_results["sentiment"] = self.analyze_sentiment(analysis_results["transcription"])

            # 4. Evaluación de dificultad
            if self.difficulty_var.get() and analysis_results["transcription"]:
                self.log_message("Evaluando dificultad...")
                analysis_results["difficulty"] = self.assess_difficulty(analysis_results["transcription"])

            # 5. Extracción de temas
            if self.topics_var.get() and analysis_results["transcription"]:
                self.log_message("Extrayendo temas...")
                analysis_results["topics"] = self.extract_topics(analysis_results["transcription"])

            # 6. Identificación de conceptos clave
            if self.concepts_var.get() and analysis_results["transcription"]:
                self.log_message("Identificando conceptos clave...")
                analysis_results["concepts"] = self.extract_key_concepts(analysis_results["transcription"])

            # 7. Generación de objetivos de aprendizaje
            if self.objectives_var.get() and analysis_results["transcription"]:
                self.log_message("Generando objetivos de aprendizaje...")
                analysis_results["objectives"] = self.generate_learning_objectives(analysis_results["transcription"])

            # 8. Resumen inteligente
            if self.summary_var.get() and analysis_results["transcription"]:
                self.log_message("Generando resumen...")
                analysis_results["summary"] = self.generate_summary(analysis_results["transcription"])

            # 9. Recomendaciones de estudio
            if self.recommendations_var.get():
                self.log_message("Generando recomendaciones...")
                analysis_results["recommendations"] = self.generate_recommendations(analysis_results)

            # Guardar resultados
            self.save_analysis_to_db(analysis_results)
            self.analysis_results = analysis_results

            self.log_message("Análisis completado exitosamente")
            self.update_status("Análisis completado")
            self.progress.stop()

            # Actualizar visualizaciones
            self.update_visualizations(analysis_results)
            self.refresh_results_list()

        except Exception as e:
            self.log_message(f"Error durante el análisis: {str(e)}")
            self.update_status("Error en análisis")
            self.progress.stop()

    def analyze_audio_features(self, file_path):
        """Analiza características técnicas del audio"""
        try:
            y, sr = librosa.load(file_path)

            features = {
                "duration": len(y) / sr,
                "sample_rate": sr,
                "tempo": float(librosa.beat.tempo(y=y, sr=sr)[0]),
                "spectral_centroid": float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))),
                "zero_crossing_rate": float(np.mean(librosa.feature.zero_crossing_rate(y))),
                "mfcc": librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13).mean(axis=1).tolist(),
                "energy": float(np.mean(librosa.feature.rms(y=y))),
                "silence_ratio": self.calculate_silence_ratio(y, sr)
            }

            return features
        except Exception as e:
            self.log_message(f"Error analizando características de audio: {str(e)}")
            return {}

    def calculate_silence_ratio(self, y, sr, threshold=0.01):
        """Calcula la proporción de silencio en el audio"""
        try:
            frame_length = int(0.025 * sr)  # 25ms frames
            hop_length = int(0.01 * sr)     # 10ms hop

            rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]
            silence_frames = np.sum(rms < threshold)
            total_frames = len(rms)

            return silence_frames / total_frames if total_frames > 0 else 0
        except:
            return 0

    def transcribe_audio(self, file_path):
        """Transcribe el audio usando Whisper"""
        try:
            y, sr = librosa.load(file_path, sr=16000)

            # Procesar con Whisper
            inputs = self.whisper_processor(y, sampling_rate=16000, return_tensors="pt")

            with torch.no_grad():
                predicted_ids = self.whisper_model.generate(inputs["input_features"])

            transcription = self.whisper_processor.batch_decode(predicted_ids, skip_special_tokens=True)[0]

            return transcription
        except Exception as e:
            self.log_message(f"Error en transcripción: {str(e)}")
            return ""

    def analyze_sentiment(self, text):
        """Analiza el sentimiento del texto"""
        try:
            # Dividir texto en chunks para análisis
            chunks = self.split_text_into_chunks(text, 500)
            sentiments = []

            for chunk in chunks:
                result = self.sentiment_analyzer(chunk)[0]
                sentiments.append(result)

            # Calcular sentimiento promedio
            positive_scores = [s['score'] for s in sentiments if s['label'] == 'POSITIVE']
            negative_scores = [s['score'] for s in sentiments if s['label'] == 'NEGATIVE']

            overall_sentiment = {
                "overall_score": np.mean([s['score'] for s in sentiments]),
                "positive_ratio": len(positive_scores) / len(sentiments) if sentiments else 0,
                "negative_ratio": len(negative_scores) / len(sentiments) if sentiments else 0,
                "emotional_stability": 1 - np.std([s['score'] for s in sentiments]) if sentiments else 0,
                "detailed_analysis": sentiments[:10]  # Primeros 10 análisis
            }

            return overall_sentiment
        except Exception as e:
            self.log_message(f"Error en análisis de sentimientos: {str(e)}")
            return {}

    def assess_difficulty(self, text):
        """Evalúa la dificultad del contenido"""
        try:
            blob = TextBlob(text)

            # Métricas de complejidad
            word_count = len(blob.words)
            sentence_count = len(blob.sentences)
            avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0

            # Complejidad del vocabulario
            unique_words = len(set([word.lower() for word in blob.words]))
            vocabulary_complexity = unique_words / word_count if word_count > 0 else 0

            # Puntuación de dificultad
            difficulty_score = (avg_sentence_length * 0.3 + vocabulary_complexity * 0.7)

            if difficulty_score < 0.3:
                level = "principiante"
            elif difficulty_score < 0.6:
                level = "intermedio"
            else:
                level = "avanzado"

            return {
                "level": level,
                "score": difficulty_score,
                "word_count": word_count,
                "sentence_count": sentence_count,
                "avg_sentence_length": avg_sentence_length,
                "vocabulary_complexity": vocabulary_complexity
            }

        except Exception as e:
            self.log_message(f"Error evaluando dificultad: {str(e)}")
            return {"level": "intermedio", "score": 0.5}

    def extract_topics(self, text):
        """Extrae temas principales del texto"""
        try:
            blob = TextBlob(text)

            # Extraer sustantivos y frases importantes
            nouns = [word for word, pos in blob.tags if pos.startswith('NN')]
            noun_phrases = list(blob.noun_phrases)

            # Frecuencia de palabras clave
            from collections import Counter
            word_freq = Counter(nouns)

            topics = {
                "main_topics": [topic for topic, freq in word_freq.most_common(10)],
                "noun_phrases": noun_phrases[:20],
                "topic_distribution": dict(word_freq.most_common(20))
            }

            return topics
        except Exception as e:
            self.log_message(f"Error extrayendo temas: {str(e)}")
            return {}

    def extract_key_concepts(self, text):
        """Identifica conceptos clave en el texto"""
        try:
            blob = TextBlob(text)

            # Identificar entidades y conceptos importantes
            sentences = blob.sentences
            important_sentences = []

            for sentence in sentences:
                # Criterios para identificar oraciones importantes
                if (len(sentence.words) > 5 and
                    any(word in str(sentence).lower() for word in
                        ['importante', 'clave', 'fundamental', 'esencial', 'básico', 'principal'])):
                    important_sentences.append(str(sentence))

            concepts = {
                "key_sentences": important_sentences[:10],
                "important_terms": self.extract_important_terms(text),
                "definitions": self.extract_definitions(text)
            }

            return concepts
        except Exception as e:
            self.log_message(f"Error extrayendo conceptos: {str(e)}")
            return {}

    def extract_important_terms(self, text):
        """Extrae términos importantes del texto"""
        try:
            blob = TextBlob(text)

            # Buscar patrones de definición
            important_terms = []
            sentences = blob.sentences

            for sentence in sentences:
                sentence_str = str(sentence).lower()
                if any(pattern in sentence_str for pattern in
                       ['es decir', 'significa', 'se define como', 'es un', 'es una']):
                    important_terms.append(str(sentence))

            return important_terms[:15]
        except:
            return []

    def extract_definitions(self, text):
        """Extrae definiciones del texto"""
        try:
            import re

            # Patrones para identificar definiciones
            definition_patterns = [
                r'(.+?)\s+es\s+(.+?)\.',
                r'(.+?)\s+significa\s+(.+?)\.',
                r'(.+?)\s+se\s+define\s+como\s+(.+?)\.'
            ]

            definitions = {}

            for pattern in definition_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    term = match[0].strip()
                    definition = match[1].strip()
                    if len(term) < 50 and len(definition) < 200:
                        definitions[term] = definition

            return definitions
        except:
            return {}

    def generate_learning_objectives(self, text):
        """Genera objetivos de aprendizaje basados en el contenido"""
        try:
            # Usar OpenAI si está disponible
            if self.config.get("openai_api_key"):
                return self.generate_objectives_with_gpt(text)
            else:
                return self.generate_objectives_heuristic(text)
        except Exception as e:
            self.log_message(f"Error generando objetivos: {str(e)}")
            return []

    def generate_objectives_with_gpt(self, text):
        """Genera objetivos usando GPT"""
        try:
            prompt = f"""
            Basándote en el siguiente contenido educativo, genera 5-8 objetivos de aprendizaje específicos y medibles.
            Los objetivos deben seguir la taxonomía de Bloom y ser claros y alcanzables.

            Contenido:
            {text[:2000]}...

            Formato de respuesta:
            1. [Objetivo de conocimiento]
            2. [Objetivo de comprensión]
            3. [Objetivo de aplicación]
            etc.
            """

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.7
            )

            objectives_text = response.choices[0].message.content
            objectives = [obj.strip() for obj in objectives_text.split('\n') if obj.strip()]

            return objectives
        except Exception as e:
            self.log_message(f"Error con GPT: {str(e)}")
            return self.generate_objectives_heuristic(text)

    def generate_objectives_heuristic(self, text):
        """Genera objetivos usando métodos heurísticos"""
        try:
            blob = TextBlob(text)
            topics = self.extract_topics(text)

            objectives = []
            main_topics = topics.get("main_topics", [])[:5]

            objective_templates = [
                "Comprender los conceptos fundamentales de {}",
                "Identificar las características principales de {}",
                "Explicar la importancia de {} en el contexto estudiado",
                "Aplicar los conocimientos sobre {} en situaciones prácticas",
                "Analizar la relación entre {} y otros conceptos relacionados"
            ]

            for i, topic in enumerate(main_topics):
                if i < len(objective_templates):
                    objectives.append(objective_templates[i].format(topic))

            return objectives
        except:
            return [
                "Comprender el contenido presentado en el audio",
                "Identificar los conceptos clave del material",
                "Aplicar los conocimientos adquiridos"
            ]

    def generate_summary(self, text):
        """Genera un resumen inteligente del contenido"""
        try:
            if self.config.get("openai_api_key"):
                return self.generate_summary_with_gpt(text)
            else:
                return self.generate_summary_heuristic(text)
        except Exception as e:
            self.log_message(f"Error generando resumen: {str(e)}")
            return ""

    def generate_summary_with_gpt(self, text):
        """Genera resumen usando GPT"""
        try:
            prompt = f"""
            Resume el siguiente contenido educativo en 3-4 párrafos, destacando:
            1. Los puntos principales
            2. Los conceptos clave
            3. Las conclusiones importantes

            Contenido:
            {text[:3000]}...
            """

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=400,
                temperature=0.7
            )

            return response.choices[0].message.content
        except Exception as e:
            self.log_message(f"Error con GPT para resumen: {str(e)}")
            return self.generate_summary_heuristic(text)

    def generate_summary_heuristic(self, text):
        """Genera resumen usando métodos heurísticos"""
        try:
            blob = TextBlob(text)
            sentences = blob.sentences

            # Seleccionar oraciones importantes por posición y contenido
            important_sentences = []

            # Primeras y últimas oraciones
            if len(sentences) > 0:
                important_sentences.append(str(sentences[0]))
            if len(sentences) > 1:
                important_sentences.append(str(sentences[-1]))

            # Oraciones con palabras clave
            keywords = ['importante', 'clave', 'fundamental', 'conclusión', 'resumen']
            for sentence in sentences:
                if any(keyword in str(sentence).lower() for keyword in keywords):
                    important_sentences.append(str(sentence))

            # Limitar longitud
            summary = '. '.join(important_sentences[:5])
            return summary[:1000] + "..." if len(summary) > 1000 else summary

        except:
            return "Resumen no disponible - Error en procesamiento"

    def generate_recommendations(self, analysis_results):
        """Genera recomendaciones de estudio personalizadas"""
        try:
            recommendations = {}

            # Recomendaciones basadas en dificultad
            difficulty = analysis_results.get("difficulty", {})
            difficulty_level = difficulty.get("level", "intermedio")

            if difficulty_level == "principiante":
                recommendations["study_approach"] = [
                    "Comenzar con vocabulario básico",
                    "Practicar repetición activa",
                    "Usar técnicas de memorización visual"
                ]
                recommendations["study_time"] = 15
            elif difficulty_level == "intermedio":
                recommendations["study_approach"] = [
                    "Combinar teoría y práctica",
                    "Crear mapas conceptuales",
                    "Practicar con ejemplos reales"
                ]
                recommendations["study_time"] = 25
            else:
                recommendations["study_approach"] = [
                    "Análisis crítico profundo",
                    "Conexión con conocimientos previos",
                    "Aplicación en proyectos complejos"
                ]
                recommendations["study_time"] = 40

            # Recomendaciones basadas en características de audio
            audio_features = analysis_results.get("audio_features", {})
            duration = audio_features.get("duration", 0)

            if duration > 3600:  # Más de 1 hora
                recommendations["listening_strategy"] = [
                    "Dividir en sesiones de 20-30 minutos",
                    "Tomar descansos regulares",
                    "Usar técnica Pomodoro"
                ]
            elif duration > 1800:  # 30-60 minutos
                recommendations["listening_strategy"] = [
                    "Escuchar en 2-3 sesiones",
                    "Tomar notas durante la escucha",
                    "Revisar conceptos al final"
                ]
            else:
                recommendations["listening_strategy"] = [
                    "Escuchar completamente una vez",
                    "Repetir secciones difíciles",
                    "Practicar síntesis inmediata"
                ]

            # Recomendaciones basadas en temas
            topics = analysis_results.get("topics", {})
            main_topics = topics.get("main_topics", [])

            if len(main_topics) > 8:
                recommendations["content_organization"] = [
                    "Crear mapa mental con todos los temas",
                    "Priorizar temas por importancia",
                    "Estudiar por bloques temáticos"
                ]
            else:
                recommendations["content_organization"] = [
                    "Estudiar linealmente",
                    "Conectar temas relacionados",
                    "Crear resúmenes por tema"
                ]

            return recommendations
        except Exception as e:
            self.log_message(f"Error generando recomendaciones: {str(e)}")
            return {}

    def split_text_into_chunks(self, text, chunk_size):
        """Divide el texto en chunks más pequeños"""
        words = text.split()
        chunks = []

        for i in range(0, len(words), chunk_size):
            chunk = ' '.join(words[i:i+chunk_size])
            chunks.append(chunk)

        return chunks

    def save_analysis_to_db(self, results):
        """Guarda los resultados del análisis en la base de datos"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO analyses (
                    file_path, file_name, transcription, sentiment_score, sentiment_label,
                    difficulty_level, topics, key_concepts, learning_objectives,
                    recommended_study_time, audio_features, summary, analysis_metadata
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                results["file_path"],
                results["file_name"],
                results["transcription"],
                results.get("sentiment", {}).get("overall_score", 0),
                results.get("difficulty", {}).get("level", ""),
                results.get("difficulty", {}).get("level", ""),
                json.dumps(results.get("topics", {})),
                json.dumps(results.get("concepts", {})),
                json.dumps(results.get("objectives", [])),
                results.get("recommendations", {}).get("study_time", 30),
                json.dumps(results.get("audio_features", {})),
                results["summary"],
                json.dumps(results.get("recommendations", {}))
            ))

            conn.commit()
            conn.close()

        except Exception as e:
            self.log_message(f"Error guardando en BD: {str(e)}")

    def update_visualizations(self, results):
        """Actualiza las visualizaciones con los resultados del análisis"""
        try:
            # Limpiar gráficos
            for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
                ax.clear()

            # Gráfico 1: Características de audio
            audio_features = results.get("audio_features", {})
            if audio_features:
                features = ['Tempo', 'Centroide', 'Energía', 'Silencio']
                values = [
                    audio_features.get("tempo", 0) / 120,  # Normalizar
                    audio_features.get("spectral_centroid", 0) / 2000,
                    audio_features.get("energy", 0) * 10,
                    audio_features.get("silence_ratio", 0)
                ]

                self.ax1.bar(features, values)
                self.ax1.set_title("Características de Audio")
                self.ax1.set_ylim(0, 1)

            # Gráfico 2: Análisis de sentimientos
            sentiment = results.get("sentiment", {})
            if sentiment:
                labels = ['Positivo', 'Negativo', 'Neutral']
                sizes = [
                    sentiment.get("positive_ratio", 0) * 100,
                    sentiment.get("negative_ratio", 0) * 100,
                    (1 - sentiment.get("positive_ratio", 0) - sentiment.get("negative_ratio", 0)) * 100
                ]

                self.ax2.pie(sizes, labels=labels, autopct='%1.1f%%')
                self.ax2.set_title("Distribución de Sentimientos")

            # Gráfico 3: Complejidad del contenido
            difficulty = results.get("difficulty", {})
            if difficulty:
                metrics = ['Palabras\nTotales', 'Oraciones', 'Long. Promedio\nOración', 'Complejidad\nVocabulario']
                values = [
                    min(difficulty.get("word_count", 0) / 1000, 1),  # Normalizar
                    min(difficulty.get("sentence_count", 0) / 100, 1),
                    min(difficulty.get("avg_sentence_length", 0) / 20, 1),
                    difficulty.get("vocabulary_complexity", 0)
                ]

                self.ax3.bar(metrics, values)
                self.ax3.set_title("Métricas de Complejidad")
                self.ax3.set_ylim(0, 1)

            # Gráfico 4: Distribución de temas
            topics = results.get("topics", {})
            if topics and "topic_distribution" in topics:
                topic_dist = topics["topic_distribution"]
                if topic_dist:
                    items = list(topic_dist.items())[:8]  # Top 8 temas
                    labels = [item[0][:10] for item in items]  # Truncar labels
                    values = [item[1] for item in items]

                    self.ax4.barh(labels, values)
                    self.ax4.set_title("Temas Principales")

            # Actualizar canvas
            self.fig.tight_layout()
            self.canvas.draw()

        except Exception as e:
            self.log_message(f"Error actualizando visualizaciones: {str(e)}")

    def log_message(self, message):
        """Agrega un mensaje al log con timestamp"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"

        self.log_text.insert(tk.END, log_message)
        self.log_text.see(tk.END)
        self.master.update_idletasks()

    def update_status(self, status):
        """Actualiza el estado mostrado en la interfaz"""
        self.status_label.config(text=status)
        self.master.update_idletasks()

    def stop_analysis(self):
        """Detiene el análisis en curso"""
        # Implementar lógica para detener el análisis
        self.progress.stop()
        self.update_status("Análisis detenido")

    def clear_analysis(self):
        """Limpia los resultados del análisis"""
        self.file_path_var.set("")
        self.log_text.delete(1.0, tk.END)
        self.analysis_results = {}
        self.update_status("Listo para analizar")

    def save_analysis_results(self):
        """Guarda los resultados del análisis en un archivo"""
        if not self.analysis_results:
            messagebox.showwarning("Advertencia", "No hay resultados para guardar")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt")]
        )

        if filename:
            try:
                if filename.endswith('.json'):
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(self.analysis_results, f, indent=2, ensure_ascii=False)
                else:
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(self.format_results_as_text(self.analysis_results))

                messagebox.showinfo("Éxito", "Resultados guardados correctamente")
            except Exception as e:
                messagebox.showerror("Error", f"Error guardando resultados: {str(e)}")

    def format_results_as_text(self, results):
        """Formatea los resultados como texto legible"""
        text = f"""ANÁLISIS DE CONTENIDO DE AUDIO
========================================

Archivo: {results.get('file_name', '')}
Fecha: {results.get('analysis_date', '')}

TRANSCRIPCIÓN:
{results.get('transcription', '')[:1000]}...

NIVEL DE DIFICULTAD: {results.get('difficulty', {}).get('level', '')}

TEMAS PRINCIPALES:
{chr(10).join([f"- {topic}" for topic in results.get('topics', {}).get('main_topics', [])[:10]])}

OBJETIVOS DE APRENDIZAJE:
{chr(10).join([f"- {obj}" for obj in results.get('objectives', [])[:8]])}

RESUMEN:
{results.get('summary', '')}

RECOMENDACIONES DE ESTUDIO:
Tiempo recomendado: {results.get('recommendations', {}).get('study_time', 30)} minutos
"""
        return text

    def save_configuration(self):
        """Guarda la configuración actual"""
        self.config["openai_api_key"] = self.openai_key_var.get()
        self.config["whisper_model"] = self.whisper_model_var.get()

        self.save_config()
        messagebox.showinfo("Éxito", "Configuración guardada correctamente")

    def test_models(self):
        """Prueba la carga de los modelos"""
        messagebox.showinfo("Información", "Probando modelos... Esto puede tomar unos minutos")
        test_thread = threading.Thread(target=self.perform_model_test)
        test_thread.daemon = True
        test_thread.start()

    def perform_model_test(self):
        """Realiza pruebas de los modelos"""
        try:
            self.log_message("Probando modelos de IA...")

            # Probar Whisper
            if hasattr(self, 'whisper_model'):
                self.log_message("✓ Modelo Whisper cargado correctamente")
            else:
                self.log_message("✗ Error con modelo Whisper")

            # Probar sentimientos
            if hasattr(self, 'sentiment_analyzer'):
                test_result = self.sentiment_analyzer("Este es un texto de prueba positivo")
                self.log_message(f"✓ Análisis de sentimientos funcionando: {test_result}")
            else:
                self.log_message("✗ Error con análisis de sentimientos")

            # Probar OpenAI
            if self.config.get("openai_api_key"):
                try:
                    openai.api_key = self.config["openai_api_key"]
                    response = openai.ChatCompletion.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": "Test"}],
                        max_tokens=5
                    )
                    self.log_message("✓ OpenAI API funcionando")
                except:
                    self.log_message("✗ Error con OpenAI API")
            else:
                self.log_message("- OpenAI API no configurada")

            self.log_message("Prueba de modelos completada")

        except Exception as e:
            self.log_message(f"Error en prueba: {str(e)}")

    def reload_models(self):
        """Recarga todos los modelos"""
        self.models_loaded = False
        self.load_ai_models_async()

    def refresh_results_list(self):
        """Actualiza la lista de resultados de análisis"""
        try:
            # Limpiar lista actual
            for item in self.results_tree.get_children():
                self.results_tree.delete(item)

            # Cargar desde base de datos
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT analysis_date, file_name, difficulty_level, id
                FROM analyses
                ORDER BY analysis_date DESC
                LIMIT 50
            ''')

            results = cursor.fetchall()

            for result in results:
                date = result[0][:16] if result[0] else ""  # Solo fecha y hora
                filename = result[1][:30] if result[1] else ""  # Truncar nombre
                difficulty = result[2] or "N/A"

                self.results_tree.insert("", tk.END, values=(date, filename, difficulty),
                                       tags=(str(result[3]),))  # ID como tag

            conn.close()

        except Exception as e:
            self.log_message(f"Error actualizando lista: {str(e)}")

    def on_result_select(self, event):
        """Maneja la selección de un resultado en la lista"""
        try:
            selection = self.results_tree.selection()
            if not selection:
                return

            item = self.results_tree.item(selection[0])
            analysis_id = item['tags'][0] if item['tags'] else None

            if analysis_id:
                self.load_analysis_details(analysis_id)

        except Exception as e:
            self.log_message(f"Error cargando detalles: {str(e)}")

    def load_analysis_details(self, analysis_id):
        """Carga los detalles de un análisis específico"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT * FROM analyses WHERE id = ?
            ''', (analysis_id,))

            result = cursor.fetchone()

            if result:
                # Actualizar campos de texto
                self.update_text_widget(self.transcript_text, result[3] or "No disponible")

                # Crear resumen formateado
                summary_content = f"""ARCHIVO: {result[2]}
FECHA: {result[4]}
NIVEL: {result[6]}
TIEMPO RECOMENDADO: {result[10]} minutos

RESUMEN:
{result[12] or 'No disponible'}

SENTIMIENTO: {result[5]:.2f if result[5] else 'N/A'}
"""
                self.update_text_widget(self.summary_text, summary_content)

                # Cargar insights
                insights_content = self.format_insights(result)
                self.update_text_widget(self.insights_text, insights_content)

            conn.close()

        except Exception as e:
            self.log_message(f"Error cargando análisis: {str(e)}")

    def format_insights(self, result):
        """Formatea los insights de un análisis"""
        try:
            insights = f"""TEMAS PRINCIPALES:
{result[7] if result[7] else 'No disponible'}

CONCEPTOS CLAVE:
{result[8] if result[8] else 'No disponible'}

OBJETIVOS DE APRENDIZAJE:
{result[9] if result[9] else 'No disponible'}

CARACTERÍSTICAS DE AUDIO:
{result[11] if result[11] else 'No disponible'}

RECOMENDACIONES:
{result[13] if result[13] else 'No disponible'}
"""
            return insights
        except:
            return "Error formateando insights"

    def update_text_widget(self, widget, content):
        """Actualiza el contenido de un widget de texto"""
        widget.config(state=tk.NORMAL)
        widget.delete(1.0, tk.END)
        widget.insert(1.0, content)
        widget.config(state=tk.DISABLED)

    def refresh_stats(self):
        """Actualiza las estadísticas"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Estadísticas generales
            cursor.execute("SELECT COUNT(*) FROM analyses")
            total_analyses = cursor.fetchone()[0]

            cursor.execute("SELECT AVG(sentiment_score) FROM analyses WHERE sentiment_score IS NOT NULL")
            avg_sentiment = cursor.fetchone()[0] or 0

            cursor.execute("SELECT difficulty_level, COUNT(*) FROM analyses GROUP BY difficulty_level")
            difficulty_dist = cursor.fetchall()

            cursor.execute("SELECT AVG(recommended_study_time) FROM analyses WHERE recommended_study_time IS NOT NULL")
            avg_study_time = cursor.fetchone()[0] or 0

            # Formatear estadísticas
            stats_text = f"""ESTADÍSTICAS GENERALES
========================

Total de análisis realizados: {total_analyses}
Puntuación promedio de sentimiento: {avg_sentiment:.2f}
Tiempo promedio de estudio recomendado: {avg_study_time:.1f} minutos

DISTRIBUCIÓN POR DIFICULTAD:
"""

            for diff, count in difficulty_dist:
                percentage = (count / total_analyses * 100) if total_analyses > 0 else 0
                stats_text += f"{diff or 'No especificado'}: {count} ({percentage:.1f}%)\n"

            # Análisis por mes
            cursor.execute('''
                SELECT strftime('%Y-%m', analysis_date) as month, COUNT(*)
                FROM analyses
                GROUP BY month
                ORDER BY month DESC
                LIMIT 6
            ''')
            monthly_data = cursor.fetchall()

            stats_text += "\nANÁLISIS POR MES (últimos 6 meses):\n"
            for month, count in monthly_data:
                stats_text += f"{month}: {count} análisis\n"

            # Actualizar widget
            self.update_text_widget(self.stats_text, stats_text)

            conn.close()

        except Exception as e:
            self.log_message(f"Error actualizando estadísticas: {str(e)}")

    def export_stats(self):
        """Exporta las estadísticas"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("CSV files", "*.csv")]
        )

        if filename:
            try:
                if filename.endswith('.csv'):
                    self.export_stats_csv(filename)
                else:
                    self.export_stats_txt(filename)

                messagebox.showinfo("Éxito", "Estadísticas exportadas correctamente")
            except Exception as e:
                messagebox.showerror("Error", f"Error exportando: {str(e)}")

    def export_stats_csv(self, filename):
        """Exporta estadísticas en formato CSV"""
        import csv

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT file_name, analysis_date, difficulty_level, sentiment_score,
                   recommended_study_time
            FROM analyses
        ''')

        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Archivo', 'Fecha', 'Dificultad', 'Sentimiento', 'Tiempo Estudio'])
            writer.writerows(cursor.fetchall())

        conn.close()

    def export_stats_txt(self, filename):
        """Exporta estadísticas en formato texto"""
        stats_content = self.stats_text.get(1.0, tk.END)

        with open(filename, 'w', encoding='utf-8') as f:
            f.write(stats_content)


def main():
    try:
        root = tk.Tk()
        app = AIContentAnalyzer(root)
        root.mainloop()
    except Exception as e:
        print(f"Error iniciando aplicación: {e}")


if __name__ == "__main__":
    main()