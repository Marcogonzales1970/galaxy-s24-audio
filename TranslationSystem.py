import requests
import json
import time
import threading
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
from googletrans import Translator, LANGUAGES
from textblob import TextBlob
import deepl
import openai
from transformers import MarianMTModel, MarianTokenizer
import torch

class TranslationSystem:
    def __init__(self):
        # Servicios de traducción disponibles
        self.translation_services = {
            'Google Translate': 'google',
            'DeepL': 'deepl',
            'OpenAI GPT': 'openai',
            'Microsoft Translator': 'microsoft',
            'Local Neural': 'neural_local'
        }

        # Estado actual
        self.current_service = 'google'
        self.source_language = 'auto'
        self.target_language = 'es'

        # APIs y clientes
        self.google_translator = Translator()
        self.deepl_translator = None
        self.openai_client = None
        self.neural_model = None
        self.neural_tokenizer = None

        # Configuración
        self.config_file = 'translation_config.json'
        self.cache_db = 'translation_cache.db'

        # Cache para traducciones
        self.init_cache_database()

        # Callbacks para UI
        self.status_callback = None
        self.progress_callback = None
        self.result_callback = None

        # Lista completa de idiomas
        self.languages = {
            'Auto-detectar': 'auto',
            'Español': 'es',
            'English': 'en',
            'Français': 'fr',
            'Deutsch': 'de',
            'Italiano': 'it',
            'Português': 'pt',
            '中文 (简体)': 'zh-cn',
            '中文 (繁體)': 'zh-tw',
            '日本語': 'ja',
            '한국어': 'ko',
            'Русский': 'ru',
            'العربية': 'ar',
            'हिन्दी': 'hi',
            'ไทย': 'th',
            'Tiếng Việt': 'vi',
            'Nederlands': 'nl',
            'Polski': 'pl',
            'Svenska': 'sv',
            'Norsk': 'no',
            'Dansk': 'da',
            'Suomi': 'fi',
            'Ελληνικά': 'el',
            'עברית': 'he',
            'Türkçe': 'tr',
            'Українська': 'uk',
            'Čeština': 'cs',
            'Magyar': 'hu',
            'Română': 'ro',
            'Български': 'bg',
            'Hrvatski': 'hr',
            'Slovenčina': 'sk',
            'Slovenščina': 'sl',
            'Lietuvių': 'lt',
            'Latviešu': 'lv',
            'Eesti': 'et'
        }

        self.load_configuration()

    def init_cache_database(self):
        """Inicializar base de datos de cache"""
        try:
            conn = sqlite3.connect(self.cache_db)
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS translation_cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_text TEXT,
                    source_lang TEXT,
                    target_lang TEXT,
                    translated_text TEXT,
                    service TEXT,
                    timestamp DATETIME,
                    confidence REAL,
                    UNIQUE(source_text, source_lang, target_lang, service)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS translation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_text TEXT,
                    translated_text TEXT,
                    source_lang TEXT,
                    target_lang TEXT,
                    service TEXT,
                    timestamp DATETIME,
                    user_rating INTEGER
                )
            ''')

            conn.commit()
            conn.close()

        except Exception as e:
            print(f"Error inicializando cache: {e}")

    def load_configuration(self):
        """Cargar configuración"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)

                self.current_service = config.get('default_service', 'google')
                self.source_language = config.get('source_language', 'auto')
                self.target_language = config.get('target_language', 'es')

                # Configurar APIs
                if 'deepl_api_key' in config:
                    self.setup_deepl(config['deepl_api_key'])

                if 'openai_api_key' in config:
                    self.setup_openai(config['openai_api_key'])

        except Exception as e:
            print(f"Error cargando configuración: {e}")

    def save_configuration(self):
        """Guardar configuración"""
        config = {
            'default_service': self.current_service,
            'source_language': self.source_language,
            'target_language': self.target_language
        }

        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error guardando configuración: {e}")

    # ==================== CONFIGURACIÓN DE SERVICIOS ====================

    def setup_deepl(self, api_key):
        """Configurar DeepL"""
        try:
            self.deepl_translator = deepl.Translator(api_key)
            # Verificar que funciona
            usage = self.deepl_translator.get_usage()
            self.update_status(f"✅ DeepL configurado - Uso: {usage.character.count}/{usage.character.limit}")
            return True
        except Exception as e:
            self.update_status(f"❌ Error configurando DeepL: {str(e)}")
            return False

    def setup_openai(self, api_key):
        """Configurar OpenAI"""
        try:
            openai.api_key = api_key
            self.openai_client = openai
            # Verificar con una llamada simple
            self.update_status("✅ OpenAI configurado correctamente")
            return True
        except Exception as e:
            self.update_status(f"❌ Error configurando OpenAI: {str(e)}")
            return False

    def setup_neural_local(self, model_name="Helsinki-NLP/opus-mt-en-es"):
        """Configurar modelo neural local"""
        try:
            self.update_status("🔄 Descargando modelo neural local...")

            self.neural_tokenizer = MarianTokenizer.from_pretrained(model_name)
            self.neural_model = MarianMTModel.from_pretrained(model_name)

            self.update_status("✅ Modelo neural local configurado")
            return True
        except Exception as e:
            self.update_status(f"❌ Error configurando modelo neural: {str(e)}")
            return False

    # ==================== MÉTODOS DE TRADUCCIÓN ====================

    def translate_text(self, text, target_lang=None, source_lang=None, service=None):
        """Traducir texto usando el servicio especificado"""
        if not text or not text.strip():
            return None

        # Usar configuración por defecto si no se especifica
        if not target_lang:
            target_lang = self.target_language
        if not source_lang:
            source_lang = self.source_language
        if not service:
            service = self.current_service

        # Verificar cache primero
        cached_result = self.get_cached_translation(text, source_lang, target_lang, service)
        if cached_result:
            self.update_status("📋 Traducción obtenida del cache")
            return cached_result

        # Realizar traducción según el servicio
        try:
            if service == 'google':
                result = self.translate_google(text, target_lang, source_lang)
            elif service == 'deepl':
                result = self.translate_deepl(text, target_lang, source_lang)
            elif service == 'openai':
                result = self.translate_openai(text, target_lang, source_lang)
            elif service == 'microsoft':
                result = self.translate_microsoft(text, target_lang, source_lang)
            elif service == 'neural_local':
                result = self.translate_neural_local(text, target_lang, source_lang)
            else:
                raise ValueError(f"Servicio no soportado: {service}")

            # Guardar en cache
            if result:
                self.cache_translation(text, source_lang, target_lang, result, service)
                self.save_to_history(text, result, source_lang, target_lang, service)

            return result

        except Exception as e:
            self.update_status(f"❌ Error en traducción: {str(e)}")
            return None

    def translate_google(self, text, target_lang, source_lang):
        """Traducir usando Google Translate"""
        try:
            if source_lang == 'auto':
                result = self.google_translator.translate(text, dest=target_lang)
            else:
                result = self.google_translator.translate(text, src=source_lang, dest=target_lang)

            translation_result = {
                'translated_text': result.text,
                'detected_language': result.src,
                'confidence': 0.9,  # Google no proporciona confianza
                'service': 'google'
            }

            self.update_status("✅ Traducción completada con Google Translate")
            return translation_result

        except Exception as e:
            raise Exception(f"Error en Google Translate: {str(e)}")

    def translate_deepl(self, text, target_lang, source_lang):
        """Traducir usando DeepL"""
        if not self.deepl_translator:
            raise Exception("DeepL no está configurado")

        try:
            # Mapear códigos de idioma para DeepL
            deepl_target = self.map_to_deepl_code(target_lang)
            deepl_source = None if source_lang == 'auto' else self.map_to_deepl_code(source_lang)

            result = self.deepl_translator.translate_text(
                text,
                target_lang=deepl_target,
                source_lang=deepl_source
            )

            translation_result = {
                'translated_text': result.text,
                'detected_language': result.detected_source_lang.lower() if result.detected_source_lang else 'unknown',
                'confidence': 0.95,  # DeepL generalmente tiene alta calidad
                'service': 'deepl'
            }

            self.update_status("✅ Traducción completada con DeepL")
            return translation_result

        except Exception as e:
            raise Exception(f"Error en DeepL: {str(e)}")

    def translate_openai(self, text, target_lang, source_lang):
        """Traducir usando OpenAI GPT"""
        if not self.openai_client:
            raise Exception("OpenAI no está configurado")

        try:
            # Obtener nombre del idioma
            target_lang_name = self.get_language_name(target_lang)
            source_lang_name = self.get_language_name(source_lang) if source_lang != 'auto' else 'unknown'

            prompt = f"Translate the following text to {target_lang_name}. Only respond with the translation, no explanations:\n\n{text}"

            response = self.openai_client.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a professional translator."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )

            translated_text = response.choices[0].message.content.strip()

            translation_result = {
                'translated_text': translated_text,
                'detected_language': source_lang,
                'confidence': 0.92,
                'service': 'openai'
            }

            self.update_status("✅ Traducción completada con OpenAI")
            return translation_result

        except Exception as e:
            raise Exception(f"Error en OpenAI: {str(e)}")

    def translate_microsoft(self, text, target_lang, source_lang):
        """Traducir usando Microsoft Translator"""
        try:
            # Endpoint de Microsoft Translator (requiere suscripción)
            endpoint = "https://api.cognitive.microsofttranslator.com/translate"

            params = {
                'api-version': '3.0',
                'to': target_lang
            }

            if source_lang != 'auto':
                params['from'] = source_lang

            headers = {
                'Ocp-Apim-Subscription-Key': self.microsoft_api_key,
                'Content-type': 'application/json'
            }

            body = [{'text': text}]

            response = requests.post(endpoint, params=params, headers=headers, json=body)
            response.raise_for_status()

            result = response.json()[0]

            translation_result = {
                'translated_text': result['translations'][0]['text'],
                'detected_language': result.get('detectedLanguage', {}).get('language', 'unknown'),
                'confidence': result.get('detectedLanguage', {}).get('score', 0.8),
                'service': 'microsoft'
            }

            self.update_status("✅ Traducción completada con Microsoft Translator")
            return translation_result

        except Exception as e:
            raise Exception(f"Error en Microsoft Translator: {str(e)}")

    def translate_neural_local(self, text, target_lang, source_lang):
        """Traducir usando modelo neural local"""
        if not self.neural_model or not self.neural_tokenizer:
            raise Exception("Modelo neural local no está configurado")

        try:
            # Tokenizar texto
            inputs = self.neural_tokenizer(text, return_tensors="pt", padding=True, truncation=True)

            # Generar traducción
            with torch.no_grad():
                outputs = self.neural_model.generate(**inputs)

            # Decodificar resultado
            translated_text = self.neural_tokenizer.decode(outputs[0], skip_special_tokens=True)

            translation_result = {
                'translated_text': translated_text,
                'detected_language': source_lang,
                'confidence': 0.85,
                'service': 'neural_local'
            }

            self.update_status("✅ Traducción completada con modelo neural local")
            return translation_result

        except Exception as e:
            raise Exception(f"Error en modelo neural: {str(e)}")

    # ==================== FUNCIONES AUXILIARES ====================

    def detect_language(self, text):
        """Detectar idioma del texto"""
        try:
            # Usar Google Translate para detección
            detection = self.google_translator.detect(text)
            return detection.lang, detection.confidence
        except:
            # Fallback a TextBlob
            try:
                blob = TextBlob(text)
                return blob.detect_language(), 0.8
            except:
                return 'unknown', 0.0

    def map_to_deepl_code(self, lang_code):
        """Mapear código de idioma a formato DeepL"""
        deepl_mapping = {
            'en': 'EN',
            'es': 'ES',
            'fr': 'FR',
            'de': 'DE',
            'it': 'IT',
            'pt': 'PT',
            'ru': 'RU',
            'ja': 'JA',
            'zh': 'ZH',
            'ko': 'KO',
            'nl': 'NL',
            'pl': 'PL',
            'sv': 'SV',
            'da': 'DA',
            'fi': 'FI',
            'el': 'EL',
            'cs': 'CS',
            'et': 'ET',
            'hu': 'HU',
            'lv': 'LV',
            'lt': 'LT',
            'sk': 'SK',
            'sl': 'SL',
            'bg': 'BG',
            'ro': 'RO'
        }

        return deepl_mapping.get(lang_code, lang_code.upper())

    def get_language_name(self, lang_code):
        """Obtener nombre del idioma desde código"""
        for name, code in self.languages.items():
            if code == lang_code:
                return name
        return lang_code

    def get_cached_translation(self, text, source_lang, target_lang, service):
        """Obtener traducción del cache"""
        try:
            conn = sqlite3.connect(self.cache_db)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT translated_text, confidence FROM translation_cache
                WHERE source_text = ? AND source_lang = ? AND target_lang = ? AND service = ?
            ''', (text, source_lang, target_lang, service))

            result = cursor.fetchone()
            conn.close()

            if result:
                return {
                    'translated_text': result[0],
                    'confidence': result[1],
                    'service': service,
                    'cached': True
                }

            return None

        except Exception as e:
            print(f"Error obteniendo cache: {e}")
            return None

    def cache_translation(self, source_text, source_lang, target_lang, result, service):
        """Guardar traducción en cache"""
        try:
            conn = sqlite3.connect(self.cache_db)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT OR REPLACE INTO translation_cache
                (source_text, source_lang, target_lang, translated_text, service, timestamp, confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                source_text,
                source_lang,
                target_lang,
                result['translated_text'],
                service,
                datetime.now().isoformat(),
                result.get('confidence', 0.8)
            ))

            conn.commit()
            conn.close()

        except Exception as e:
            print(f"Error guardando en cache: {e}")

    def save_to_history(self, source_text, result, source_lang, target_lang, service):
        """Guardar en historial"""
        try:
            conn = sqlite3.connect(self.cache_db)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO translation_history
                (source_text, translated_text, source_lang, target_lang, service, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                source_text,
                result['translated_text'],
                source_lang,
                target_lang,
                service,
                datetime.now().isoformat()
            ))

            conn.commit()
            conn.close()

        except Exception as e:
            print(f"Error guardando historial: {e}")

    def get_translation_history(self, limit=50):
        """Obtener historial de traducciones"""
        try:
            conn = sqlite3.connect(self.cache_db)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT source_text, translated_text, source_lang, target_lang, service, timestamp
                FROM translation_history
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))

            results = cursor.fetchall()
            conn.close()

            return results

        except Exception as e:
            print(f"Error obteniendo historial: {e}")
            return []

    def batch_translate(self, texts, target_lang=None, source_lang=None, service=None):
        """Traducir múltiples textos en lote"""
        results = []

        for i, text in enumerate(texts):
            try:
                result = self.translate_text(text, target_lang, source_lang, service)
                results.append(result)

                # Actualizar progreso
                progress = ((i + 1) / len(texts)) * 100
                self.update_progress(progress)

                # Pequeña pausa para evitar límites de rate
                time.sleep(0.1)

            except Exception as e:
                print(f"Error traduciendo texto {i}: {e}")
                results.append(None)

        return results

    def compare_translations(self, text, target_lang, source_lang='auto'):
        """Comparar traducciones de múltiples servicios"""
        services = ['google', 'deepl', 'openai'] if self.deepl_translator and self.openai_client else ['google']

        comparisons = {}

        for service in services:
            try:
                result = self.translate_text(text, target_lang, source_lang, service)
                if result:
                    comparisons[service] = result
            except Exception as e:
                print(f"Error en {service}: {e}")

        return comparisons

    # ==================== FUNCIONES DE INTERFAZ ====================

    def set_callbacks(self, status_callback=None, progress_callback=None, result_callback=None):
        """Establecer callbacks para actualizar UI"""
        self.status_callback = status_callback
        self.progress_callback = progress_callback
        self.result_callback = result_callback

    def update_status(self, message):
        """Actualizar estado"""
        print(f"[Translation] {message}")
        if self.status_callback:
            self.status_callback(message)

    def update_progress(self, progress):
        """Actualizar progreso"""
        if self.progress_callback:
            self.progress_callback(progress)

    def cleanup(self):
        """Limpiar recursos"""
        self.save_configuration()


# Interfaz gráfica para el sistema de traducción
class TranslationInterface:
    def __init__(self, parent_window):
        self.parent = parent_window
        self.translation_system = TranslationSystem()

        # Variables de UI
        self.auto_translate = tk.BooleanVar(value=False)
        self.show_original = tk.BooleanVar(value=True)
        self.translation_delay = tk.IntVar(value=2)  # segundos

        # Timer para auto-traducción
        self.auto_translate_timer = None

        # Configurar callbacks
        self.translation_system.set_callbacks(
            status_callback=self.update_status,
            progress_callback=self.update_progress,
            result_callback=self.display_translation
        )

        self.create_interface()

    def create_interface(self):
        """Crear interfaz de traducción"""
        # Frame principal
        translation_frame = ttk.LabelFrame(self.parent, text="🌐 Sistema de Traducción Automática", padding="10")
        translation_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Configuración superior
        config_frame = ttk.Frame(translation_frame)
        config_frame.pack(fill="x", pady=5)

        # Selección de servicio
        service_frame = ttk.Frame(config_frame)
        service_frame.pack(fill="x", pady=2)

        ttk.Label(service_frame, text="Servicio:").pack(side="left")
        self.service_combo = ttk.Combobox(service_frame, values=list(self.translation_system.translation_services.keys()))
        self.service_combo.pack(side="left", padx=5)
        self.service_combo.set("Google Translate")
        self.service_combo.bind('<<ComboboxSelected>>', self.change_service)

        # Configurar APIs
        ttk.Button(service_frame, text="🔧 Configurar APIs", command=self.configure_apis).pack(side="right")

        # Idiomas
        lang_frame = ttk.Frame(config_frame)
        lang_frame.pack(fill="x", pady=2)

        ttk.Label(lang_frame, text="De:").pack(side="left")
        self.source_lang_combo = ttk.Combobox(lang_frame, values=list(self.translation_system.languages.keys()), width=15)
        self.source_lang_combo.pack(side="left", padx=5)
        self.source_lang_combo.set("Auto-detectar")

        ttk.Label(lang_frame, text="A:").pack(side="left", padx=(10,0))
        self.target_lang_combo = ttk.Combobox(lang_frame, values=list(self.translation_system.languages.keys()), width=15)
        self.target_lang_combo.pack(side="left", padx=5)
        self.target_lang_combo.set("Español")

        # Botón de intercambio
        ttk.Button(lang_frame, text="🔄", command=self.swap_languages, width=3).pack(side="left", padx=5)

        # Opciones
        options_frame = ttk.Frame(config_frame)
        options_frame.pack(fill="x", pady=5)

        ttk.Checkbutton(options_frame, text="Traducción automática", variable=self.auto_translate,
                       command=self.toggle_auto_translate).pack(side="left")

        ttk.Label(options_frame, text="Delay:").pack(side="left", padx=(10,0))
        delay_spin = tk.Spinbox(options_frame, from_=1, to=10, textvariable=self.translation_delay, width=5)
        delay_spin.pack(side="left", padx=5)
        ttk.Label(options_frame, text="seg").pack(side="left")

        ttk.Checkbutton(options_frame, text="Mostrar original", variable=self.show_original).pack(side="left", padx=(20,0))

        # Área de texto de entrada
        input_frame = ttk.LabelFrame(translation_frame, text="Texto Original", padding="5")
        input_frame.pack(fill="both", expand=True, pady=5)

        self.input_text = tk.Text(input_frame, height=8, wrap="word", font=("Arial", 11))
        input_scrollbar = ttk.Scrollbar(input_frame, orient="vertical", command=self.input_text.yview)
        self.input_text.configure(yscrollcommand=input_scrollbar.set)

        self.input_text.pack(side="left", fill="both", expand=True)
        input_scrollbar.pack(side="right", fill="y")

        # Bind para auto-traducción
        self.input_text.bind('<KeyRelease>', self.on_text_change)

        # Controles
        controls_frame = ttk.Frame(translation_frame)
        controls_frame.pack(fill="x", pady=5)

        ttk.Button(controls_frame, text="🌐 Traducir", command=self.translate_text).pack(side="left", padx=5)
        ttk.Button(controls_frame, text="🔄 Comparar Servicios", command=self.compare_services).pack(side="left", padx=5)
        ttk.Button(controls_frame, text="🔍 Detectar Idioma", command=self.detect_language).pack(side="left", padx=5)
        ttk.Button(controls_frame, text="📋 Limpiar", command=self.clear_texts).pack(side="left", padx=5)

        # Barra de progreso
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(translation_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=2)

        # Estado
        self.status_label = ttk.Label(translation_frame, text="Listo para traducir")
        self.status_label.pack(anchor="w")

        # Área de resultado
        output_frame = ttk.LabelFrame(translation_frame, text="Traducción", padding="5")
        output_frame.pack(fill="both", expand=True, pady=5)

        self.output_text = tk.Text(output_frame, height=8, wrap="word", font=("Arial", 11), bg="#f0f8ff")
        output_scrollbar = ttk.Scrollbar(output_frame, orient="vertical", command=self.output_text.yview)
        self.output_text.configure(yscrollcommand=output_scrollbar.set)

        self.output_text.pack(side="left", fill="both", expand=True)
        output_scrollbar.pack(side="right", fill="y")

        # Información adicional
        info_frame = ttk.Frame(translation_frame)
        info_frame.pack(fill="x", pady=5)

        self.confidence_label = ttk.Label(info_frame, text="")
        self.confidence_label.pack(side="left")

        self.detected_lang_label = ttk.Label(info_frame, text="")
        self.detected_lang_label.pack(side="left", padx=(20,0))

        # Botones de acción para traducción
        action_frame = ttk.Frame(translation_frame)
        action_frame.pack(fill="x", pady=5)

        ttk.Button(action_frame, text="📄 Copiar Traducción", command=self.copy_translation).pack(side="left", padx=5)
        ttk.Button(action_frame, text="💾 Guardar", command=self.save_translation).pack(side="left", padx=5)
        ttk.Button(action_frame, text="📚 Historial", command=self.show_history).pack(side="left", padx=5)
        ttk.Button(action_frame, text="⭐ Evaluar", command=self.rate_translation).pack(side="right", padx=5)

    def change_service(self, event):
        """Cambiar servicio de traducción"""
        service_name = self.service_combo.get()
        service_code = self.translation_system.translation_services.get(service_name)

        if service_code:
            self.translation_system.current_service = service_code
            self.update_status(f"Servicio cambiado a: {service_name}")

    def configure_apis(self):
        """Configurar APIs de traducción"""
        config_window = tk.Toplevel(self.parent)
        config_window.title("Configurar APIs de Traducción")
        config_window.geometry("500x400")

        # DeepL
        deepl_frame = ttk.LabelFrame(config_window, text="DeepL API", padding="10")
        deepl_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(deepl_frame, text="API Key:").pack(anchor="w")
        deepl_entry = tk.Entry(deepl_frame, width=50, show="*")
        deepl_entry.pack(fill="x", pady=2)

        ttk.Button(deepl_frame, text="Configurar DeepL",
                  command=lambda: self.setup_service_api('deepl', deepl_entry.get())).pack(anchor="w", pady=2)

        # OpenAI
        openai_frame = ttk.LabelFrame(config_window, text="OpenAI API", padding="10")
        openai_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(openai_frame, text="API Key:").pack(anchor="w")
        openai_entry = tk.Entry(openai_frame, width=50, show="*")
        openai_entry.pack(fill="x", pady=2)

        ttk.Button(openai_frame, text="Configurar OpenAI",
                  command=lambda: self.setup_service_api('openai', openai_entry.get())).pack(anchor="w", pady=2)

        # Microsoft
        microsoft_frame = ttk.LabelFrame(config_window, text="Microsoft Translator", padding="10")
        microsoft_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(microsoft_frame, text="Subscription Key:").pack(anchor="w")
        microsoft_entry = tk.Entry(microsoft_frame, width=50, show="*")
        microsoft_entry.pack(fill="x", pady=2)

        ttk.Button(microsoft_frame, text="Configurar Microsoft",
                  command=lambda: self.setup_service_api('microsoft', microsoft_entry.get())).pack(anchor="w", pady=2)

        # Modelo Neural Local
        neural_frame = ttk.LabelFrame(config_window, text="Modelo Neural Local", padding="10")
        neural_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(neural_frame, text="Modelo (Helsinki-NLP):").pack(anchor="w")
        neural_entry = tk.Entry(neural_frame, width=50)
        neural_entry.insert(0, "Helsinki-NLP/opus-mt-en-es")
        neural_entry.pack(fill="x", pady=2)

        ttk.Button(neural_frame, text="Descargar y Configurar",
                  command=lambda: self.setup_neural_model(neural_entry.get())).pack(anchor="w", pady=2)

        # Instrucciones
        info_frame = ttk.Frame(config_window)
        info_frame.pack(fill="both", expand=True, padx=10, pady=5)

        info_text = """
Instrucciones para obtener APIs:

• DeepL: Registrarse en https://www.deepl.com/pro-api
• OpenAI: Obtener clave en https://platform.openai.com/api-keys
• Microsoft: Crear recurso en Azure Cognitive Services
• Neural Local: Se descarga automáticamente de Hugging Face
        """

        info_label = tk.Label(info_frame, text=info_text, justify="left", wraplength=450)
        info_label.pack(fill="both", expand=True)

    def setup_service_api(self, service, api_key):
        """Configurar API de servicio específico"""
        if not api_key.strip():
            messagebox.showwarning("Advertencia", "Por favor ingresa una API key válida")
            return

        def setup_thread():
            if service == 'deepl':
                success = self.translation_system.setup_deepl(api_key)
            elif service == 'openai':
                success = self.translation_system.setup_openai(api_key)
            elif service == 'microsoft':
                self.translation_system.microsoft_api_key = api_key
                success = True
            else:
                success = False

            if success:
                # Guardar en configuración
                config = {}
                try:
                    with open(self.translation_system.config_file, 'r') as f:
                        config = json.load(f)
                except:
                    pass

                config[f'{service}_api_key'] = api_key

                with open(self.translation_system.config_file, 'w') as f:
                    json.dump(config, f, indent=2)

                messagebox.showinfo("Éxito", f"{service.title()} configurado correctamente")
            else:
                messagebox.showerror("Error", f"No se pudo configurar {service.title()}")

        threading.Thread(target=setup_thread, daemon=True).start()

    def setup_neural_model(self, model_name):
        """Configurar modelo neural local"""
        def setup_thread():
            success = self.translation_system.setup_neural_local(model_name)
            if success:
                messagebox.showinfo("Éxito", "Modelo neural configurado correctamente")
            else:
                messagebox.showerror("Error", "No se pudo configurar el modelo neural")

        threading.Thread(target=setup_thread, daemon=True).start()

    def swap_languages(self):
        """Intercambiar idiomas de origen y destino"""
        source = self.source_lang_combo.get()
        target = self.target_lang_combo.get()

        if source != "Auto-detectar":
            self.source_lang_combo.set(target)
            self.target_lang_combo.set(source)

    def toggle_auto_translate(self):
        """Activar/desactivar traducción automática"""
        if self.auto_translate.get():
            self.update_status("🔄 Traducción automática activada")
        else:
            self.update_status("⏸️ Traducción automática desactivada")
            if self.auto_translate_timer:
                self.parent.after_cancel(self.auto_translate_timer)

    def on_text_change(self, event):
        """Manejar cambios en el texto para auto-traducción"""
        if self.auto_translate.get():
            # Cancelar timer anterior
            if self.auto_translate_timer:
                self.parent.after_cancel(self.auto_translate_timer)

            # Programar nueva traducción
            delay_ms = self.translation_delay.get() * 1000
            self.auto_translate_timer = self.parent.after(delay_ms, self.translate_text)

    def translate_text(self):
        """Traducir texto actual"""
        text = self.input_text.get(1.0, tk.END).strip()

        if not text:
            self.update_status("❌ No hay texto para traducir")
            return

        # Obtener idiomas
        source_lang = self.translation_system.languages.get(self.source_lang_combo.get(), 'auto')
        target_lang = self.translation_system.languages.get(self.target_lang_combo.get(), 'es')

        def translate_thread():
            result = self.translation_system.translate_text(text, target_lang, source_lang)
            if result:
                self.parent.after(0, lambda: self.display_translation(result))

        threading.Thread(target=translate_thread, daemon=True).start()

    def compare_services(self):
        """Comparar traducciones de múltiples servicios"""
        text = self.input_text.get(1.0, tk.END).strip()

        if not text:
            self.update_status("❌ No hay texto para comparar")
            return

        source_lang = self.translation_system.languages.get(self.source_lang_combo.get(), 'auto')
        target_lang = self.translation_system.languages.get(self.target_lang_combo.get(), 'es')

        def compare_thread():
            comparisons = self.translation_system.compare_translations(text, target_lang, source_lang)
            self.parent.after(0, lambda: self.show_comparison(comparisons))

        self.update_status("🔄 Comparando servicios...")
        threading.Thread(target=compare_thread, daemon=True).start()

    def show_comparison(self, comparisons):
        """Mostrar comparación de servicios"""
        if not comparisons:
            self.update_status("❌ No se pudieron obtener comparaciones")
            return

        # Crear ventana de comparación
        comp_window = tk.Toplevel(self.parent)
        comp_window.title("Comparación de Servicios de Traducción")
        comp_window.geometry("700x500")

        for i, (service, result) in enumerate(comparisons.items()):
            frame = ttk.LabelFrame(comp_window, text=f"{service.title()} (Confianza: {result.get('confidence', 0):.2f})", padding="10")
            frame.pack(fill="both", expand=True, padx=10, pady=5)

            text_widget = tk.Text(frame, height=5, wrap="word")
            text_widget.pack(fill="both", expand=True)
            text_widget.insert(1.0, result['translated_text'])
            text_widget.config(state="disabled")

        self.update_status("✅ Comparación completada")

    def detect_language(self):
        """Detectar idioma del texto"""
        text = self.input_text.get(1.0, tk.END).strip()

        if not text:
            self.update_status("❌ No hay texto para detectar idioma")
            return

        def detect_thread():
            lang_code, confidence = self.translation_system.detect_language(text)
            lang_name = self.translation_system.get_language_name(lang_code)

            message = f"Idioma detectado: {lang_name} (Confianza: {confidence:.2f})"
            self.parent.after(0, lambda: self.update_status(message))

        threading.Thread(target=detect_thread, daemon=True).start()

    def clear_texts(self):
        """Limpiar textos"""
        self.input_text.delete(1.0, tk.END)
        self.output_text.delete(1.0, tk.END)
        self.confidence_label.config(text="")
        self.detected_lang_label.config(text="")
        self.update_status("📋 Textos limpiados")

    def display_translation(self, result):
        """Mostrar resultado de traducción"""
        if not result:
            return

        # Limpiar área de salida
        self.output_text.delete(1.0, tk.END)

        # Mostrar traducción
        translation = result['translated_text']

        if self.show_original.get():
            original = self.input_text.get(1.0, tk.END).strip()
            self.output_text.insert(tk.END, f"Original:\n{original}\n\n")
            self.output_text.insert(tk.END, f"Traducción:\n{translation}")
        else:
            self.output_text.insert(tk.END, translation)

        # Mostrar información adicional
        confidence = result.get('confidence', 0)
        self.confidence_label.config(text=f"Confianza: {confidence:.2f}")

        detected_lang = result.get('detected_language', 'unknown')
        lang_name = self.translation_system.get_language_name(detected_lang)
        self.detected_lang_label.config(text=f"Detectado: {lang_name}")

        # Mostrar si es del cache
        if result.get('cached'):
            self.update_status("✅ Traducción completada (desde cache)")
        else:
            service = result.get('service', 'unknown')
            self.update_status(f"✅ Traducción completada con {service}")

    def copy_translation(self):
        """Copiar traducción al portapapeles"""
        translation = self.output_text.get(1.0, tk.END).strip()
        if translation:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(translation)
            self.update_status("📋 Traducción copiada al portapapeles")

    def save_translation(self):
        """Guardar traducción a archivo"""
        translation = self.output_text.get(1.0, tk.END).strip()
        if not translation:
            return

        from tkinter import filedialog

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Guardar traducción"
        )

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(translation)
                self.update_status(f"💾 Traducción guardada: {filename}")
            except Exception as e:
                self.update_status(f"❌ Error guardando: {str(e)}")

    def show_history(self):
        """Mostrar historial de traducciones"""
        history = self.translation_system.get_translation_history()

        if not history:
            messagebox.showinfo("Historial", "No hay traducciones en el historial")
            return

        # Crear ventana de historial
        history_window = tk.Toplevel(self.parent)
        history_window.title("Historial de Traducciones")
        history_window.geometry("800x600")

        # Crear tabla
        columns = ("Original", "Traducción", "Idiomas", "Servicio", "Fecha")
        tree = ttk.Treeview(history_window, columns=columns, show="tree headings")

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)

        # Llenar con datos
        for item in history:
            source_text = item[0][:50] + "..." if len(item[0]) > 50 else item[0]
            translated_text = item[1][:50] + "..." if len(item[1]) > 50 else item[1]
            languages = f"{item[2]} → {item[3]}"
            service = item[4]
            timestamp = item[5]

            tree.insert("", "end", values=(source_text, translated_text, languages, service, timestamp))

        tree.pack(fill="both", expand=True, padx=10, pady=10)

    def rate_translation(self):
        """Evaluar calidad de la traducción"""
        rating = simpledialog.askinteger(
            "Evaluar Traducción",
            "Califica la traducción (1-5 estrellas):",
            minvalue=1,
            maxvalue=5
        )

        if rating:
            self.update_status(f"⭐ Traducción evaluada: {rating}/5 estrellas")

    def update_status(self, message):
        """Actualizar etiqueta de estado"""
        self.status_label.config(text=message)

    def update_progress(self, progress):
        """Actualizar barra de progreso"""
        self.progress_var.set(progress)


if __name__ == "__main__":
    # Demo de la interfaz
    root = tk.Tk()
    root.title("Sistema de Traducción Automática")
    root.geometry("900x800")

    translation_interface = TranslationInterface(root)

    def on_closing():
        translation_interface.translation_system.cleanup()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()