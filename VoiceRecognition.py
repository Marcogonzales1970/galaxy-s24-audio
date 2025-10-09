import speech_recognition as sr
import pyttsx3
import pyaudio
import wave
import threading
import time
import os
import json
from datetime import datetime
import numpy as np
from scipy import signal
import librosa
import tkinter as tk
from tkinter import messagebox, ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from difflib import SequenceMatcher
import requests
from textdistance import jaro_winkler

class VoiceRecognitionSystem:
    def __init__(self):
        # Configuración de reconocimiento de voz
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        # Configuración de síntesis de voz
        self.tts_engine = pyttsx3.init()
        self.setup_tts()

        # Variables de estado
        self.is_recording = False
        self.is_listening = False
        self.current_language = "es-ES"  # Español por defecto
        self.recording_data = []
        self.analysis_results = {}

        # Configuración de audio
        self.sample_rate = 44100
        self.chunk_size = 1024
        self.audio_format = pyaudio.paInt16
        self.channels = 1

        # PyAudio instance
        self.audio = pyaudio.PyAudio()

        # Callbacks para UI
        self.status_callback = None
        self.progress_callback = None
        self.results_callback = None

        # Configurar micrófono
        self.setup_microphone()

        # Idiomas soportados
        self.supported_languages = {
            "Español": "es-ES",
            "English (US)": "en-US",
            "English (UK)": "en-GB",
            "Français": "fr-FR",
            "Deutsch": "de-DE",
            "Italiano": "it-IT",
            "Português": "pt-BR",
            "中文": "zh-CN",
            "日本語": "ja-JP",
            "한국어": "ko-KR",
            "Русский": "ru-RU"
        }

        # Configuración de evaluación
        self.evaluation_criteria = {
            'pronunciation': 0.3,
            'fluency': 0.2,
            'accuracy': 0.3,
            'intonation': 0.2
        }

    def setup_tts(self):
        """Configurar motor de síntesis de voz"""
        voices = self.tts_engine.getProperty('voices')

        # Buscar voz en español si está disponible
        for voice in voices:
            if 'spanish' in voice.name.lower() or 'es' in voice.id.lower():
                self.tts_engine.setProperty('voice', voice.id)
                break

        # Configurar velocidad y volumen
        self.tts_engine.setProperty('rate', 150)  # Palabras por minuto
        self.tts_engine.setProperty('volume', 0.8)  # Volumen (0.0 a 1.0)

    def setup_microphone(self):
        """Configurar y calibrar micrófono"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)

            # Configurar niveles de energía
            self.recognizer.energy_threshold = 300
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.pause_threshold = 0.8
            self.recognizer.operation_timeout = None
            self.recognizer.phrase_threshold = 0.3
            self.recognizer.non_speaking_duration = 0.8

            self.update_status("🎤 Micrófono configurado correctamente")
            return True

        except Exception as e:
            self.update_status(f"❌ Error configurando micrófono: {str(e)}")
            return False

    def set_language(self, language_name):
        """Establecer idioma de reconocimiento"""
        if language_name in self.supported_languages:
            self.current_language = self.supported_languages[language_name]
            self.update_status(f"🌍 Idioma cambiado a: {language_name}")

            # Cambiar voz del TTS si es posible
            self.change_tts_voice(language_name)
            return True
        return False

    def change_tts_voice(self, language_name):
        """Cambiar voz del TTS según el idioma"""
        voices = self.tts_engine.getProperty('voices')

        # Mapeo de idiomas a identificadores de voz
        voice_mapping = {
            "Español": ["spanish", "es"],
            "English (US)": ["english", "en", "us"],
            "English (UK)": ["english", "en", "uk"],
            "Français": ["french", "fr"],
            "Deutsch": ["german", "de"],
            "Italiano": ["italian", "it"],
            "Português": ["portuguese", "pt"]
        }

        if language_name in voice_mapping:
            search_terms = voice_mapping[language_name]

            for voice in voices:
                voice_lower = voice.name.lower()
                if any(term in voice_lower for term in search_terms):
                    self.tts_engine.setProperty('voice', voice.id)
                    break

    def start_recording(self, duration=5):
        """Iniciar grabación de voz"""
        if self.is_recording:
            return False

        self.is_recording = True
        self.recording_data = []

        def record_thread():
            try:
                stream = self.audio.open(
                    format=self.audio_format,
                    channels=self.channels,
                    rate=self.sample_rate,
                    input=True,
                    frames_per_buffer=self.chunk_size
                )

                self.update_status("🔴 Grabando... Habla ahora")

                frames = []
                for i in range(0, int(self.sample_rate / self.chunk_size * duration)):
                    if not self.is_recording:
                        break

                    data = stream.read(self.chunk_size)
                    frames.append(data)

                    # Actualizar progreso
                    progress = (i / (self.sample_rate / self.chunk_size * duration)) * 100
                    self.update_progress(progress)

                stream.stop_stream()
                stream.close()

                # Convertir a numpy array para análisis
                audio_data = b''.join(frames)
                self.recording_data = np.frombuffer(audio_data, dtype=np.int16)

                self.is_recording = False
                self.update_status("✅ Grabación completada")

                # Procesar automáticamente
                self.process_recording()

            except Exception as e:
                self.is_recording = False
                self.update_status(f"❌ Error en grabación: {str(e)}")

        threading.Thread(target=record_thread, daemon=True).start()
        return True

    def stop_recording(self):
        """Detener grabación"""
        self.is_recording = False
        self.update_status("⏹️ Grabación detenida")

    def process_recording(self):
        """Procesar grabación y realizar análisis"""
        if len(self.recording_data) == 0:
            self.update_status("❌ No hay datos de grabación")
            return None

        self.update_status("🔍 Analizando grabación...")

        try:
            # Convertir a audio reconocible
            audio_bytes = self.recording_data.tobytes()
            audio_data = sr.AudioData(audio_bytes, self.sample_rate, 2)

            # Reconocimiento de voz
            text_result = self.recognize_speech(audio_data)

            # Análisis de calidad de audio
            audio_quality = self.analyze_audio_quality()

            # Análisis de pronunciación (si hay texto de referencia)
            pronunciation_score = self.analyze_pronunciation()

            # Análisis de fluidez
            fluency_score = self.analyze_fluency()

            # Crear resultado completo
            results = {
                'transcription': text_result,
                'audio_quality': audio_quality,
                'pronunciation_score': pronunciation_score,
                'fluency_score': fluency_score,
                'overall_score': self.calculate_overall_score(pronunciation_score, fluency_score, audio_quality),
                'timestamp': datetime.now().isoformat(),
                'language': self.current_language
            }

            self.analysis_results = results

            # Notificar resultados
            if self.results_callback:
                self.results_callback(results)

            self.update_status("✅ Análisis completado")
            return results

        except Exception as e:
            self.update_status(f"❌ Error procesando: {str(e)}")
            return None

    def recognize_speech(self, audio_data):
        """Reconocer texto desde audio"""
        try:
            # Usar Google Speech Recognition
            text = self.recognizer.recognize_google(
                audio_data,
                language=self.current_language
            )

            self.update_status(f"📝 Texto reconocido: {text}")
            return text

        except sr.UnknownValueError:
            self.update_status("❌ No se pudo entender el audio")
            return ""
        except sr.RequestError as e:
            self.update_status(f"❌ Error del servicio: {str(e)}")
            return ""

    def analyze_audio_quality(self):
        """Analizar calidad del audio grabado"""
        if len(self.recording_data) == 0:
            return 0

        try:
            # Convertir a float para análisis
            audio_float = self.recording_data.astype(np.float32) / 32768.0

            # Calcular métricas de calidad

            # 1. Relación señal-ruido (SNR)
            signal_power = np.mean(audio_float ** 2)

            # Estimar ruido (primeros y últimos 0.5 segundos)
            noise_samples = int(0.5 * self.sample_rate)
            noise_start = audio_float[:noise_samples]
            noise_end = audio_float[-noise_samples:]
            noise_power = np.mean(np.concatenate([noise_start, noise_end]) ** 2)

            if noise_power > 0:
                snr = 10 * np.log10(signal_power / noise_power)
            else:
                snr = 40  # SNR muy alto si no hay ruido detectado

            # 2. Nivel de volumen
            rms_level = np.sqrt(np.mean(audio_float ** 2))
            volume_score = min(rms_level * 100, 100)  # Normalizar a 0-100

            # 3. Distorsión (clipping)
            max_amplitude = np.max(np.abs(audio_float))
            clipping_score = 100 if max_amplitude < 0.95 else 50

            # 4. Claridad espectral
            freqs, psd = signal.welch(audio_float, self.sample_rate)

            # Energía en frecuencias de voz humana (85-255 Hz fundamental, 255-2000 Hz formantes)
            voice_freq_mask = (freqs >= 85) & (freqs <= 2000)
            voice_energy = np.sum(psd[voice_freq_mask])
            total_energy = np.sum(psd)

            if total_energy > 0:
                clarity_score = (voice_energy / total_energy) * 100
            else:
                clarity_score = 0

            # Puntuación general de calidad
            quality_score = (
                min(max(snr, 0), 40) / 40 * 30 +  # SNR (30%)
                volume_score / 100 * 25 +          # Volumen (25%)
                clipping_score / 100 * 20 +        # Sin distorsión (20%)
                clarity_score / 100 * 25           # Claridad (25%)
            )

            return min(max(quality_score, 0), 100)

        except Exception as e:
            print(f"Error en análisis de calidad: {e}")
            return 50  # Puntuación neutra en caso de error

    def analyze_pronunciation(self, reference_text=""):
        """Analizar pronunciación comparando con texto de referencia"""
        if not hasattr(self, 'analysis_results') or not self.analysis_results.get('transcription'):
            return 50  # Puntuación neutra si no hay transcripción

        transcribed_text = self.analysis_results.get('transcription', '')

        if not reference_text:
            # Sin texto de referencia, evaluar solo claridad de pronunciación
            # Basado en la confianza del reconocimiento y métricas de audio
            audio_quality = self.analysis_results.get('audio_quality', 50)

            # Si el texto fue reconocido exitosamente, es buena señal
            if transcribed_text:
                base_score = 70 + (audio_quality * 0.3)
            else:
                base_score = 30

            return min(max(base_score, 0), 100)

        # Con texto de referencia, comparar similitud
        similarity = self.calculate_text_similarity(reference_text, transcribed_text)

        # Análisis de fonemas (simplificado)
        phonetic_score = self.analyze_phonetic_similarity(reference_text, transcribed_text)

        # Combinar puntuaciones
        pronunciation_score = (similarity * 0.6 + phonetic_score * 0.4) * 100

        return min(max(pronunciation_score, 0), 100)

    def analyze_fluency(self):
        """Analizar fluidez del habla"""
        if len(self.recording_data) == 0:
            return 0

        try:
            audio_float = self.recording_data.astype(np.float32) / 32768.0

            # Detectar pausas y segmentos de habla
            speech_segments = self.detect_speech_segments(audio_float)

            if len(speech_segments) == 0:
                return 0

            # Calcular métricas de fluidez

            # 1. Duración total de habla vs pausas
            total_duration = len(audio_float) / self.sample_rate
            speech_duration = sum(end - start for start, end in speech_segments)
            speech_ratio = speech_duration / total_duration if total_duration > 0 else 0

            # 2. Número de pausas (menos pausas = más fluidez)
            num_pauses = max(len(speech_segments) - 1, 0)
            pause_penalty = min(num_pauses * 5, 30)  # Penalizar pausas excesivas

            # 3. Duración promedio de segmentos (segmentos muy cortos indican hesitación)
            if speech_segments:
                avg_segment_duration = speech_duration / len(speech_segments)
                segment_score = min(avg_segment_duration * 20, 40)  # Normalizar
            else:
                segment_score = 0

            # 4. Variabilidad de velocidad (constancia en el ritmo)
            segment_durations = [end - start for start, end in speech_segments]
            if len(segment_durations) > 1:
                duration_std = np.std(segment_durations)
                consistency_score = max(30 - duration_std * 10, 0)
            else:
                consistency_score = 30

            # Puntuación final de fluidez
            fluency_score = (
                speech_ratio * 40 +           # Proporción de habla (40%)
                max(40 - pause_penalty, 0) + # Pausas apropiadas (40%)
                segment_score * 0.5 +         # Duración de segmentos (20%)
                consistency_score * 0.2       # Consistencia (20%)
            )

            return min(max(fluency_score, 0), 100)

        except Exception as e:
            print(f"Error en análisis de fluidez: {e}")
            return 50

    def detect_speech_segments(self, audio_data, min_segment_duration=0.3):
        """Detectar segmentos de habla en el audio"""
        # Calcular energía en ventanas
        window_size = int(0.025 * self.sample_rate)  # 25ms windows
        hop_size = int(0.010 * self.sample_rate)     # 10ms hop

        energy = []
        for i in range(0, len(audio_data) - window_size, hop_size):
            window = audio_data[i:i + window_size]
            energy.append(np.sum(window ** 2))

        if len(energy) == 0:
            return []

        # Normalizar energía
        energy = np.array(energy)
        energy = (energy - np.min(energy)) / (np.max(energy) - np.min(energy) + 1e-8)

        # Threshold adaptativo
        threshold = np.mean(energy) + 0.5 * np.std(energy)

        # Detectar segmentos por encima del threshold
        speech_frames = energy > threshold

        # Convertir frames a timestamps
        segments = []
        in_speech = False
        start_time = 0

        for i, is_speech in enumerate(speech_frames):
            current_time = i * hop_size / self.sample_rate

            if is_speech and not in_speech:
                # Inicio de segmento de habla
                start_time = current_time
                in_speech = True
            elif not is_speech and in_speech:
                # Fin de segmento de habla
                duration = current_time - start_time
                if duration >= min_segment_duration:
                    segments.append((start_time, current_time))
                in_speech = False

        # Agregar último segmento si termina en habla
        if in_speech:
            duration = len(audio_data) / self.sample_rate - start_time
            if duration >= min_segment_duration:
                segments.append((start_time, len(audio_data) / self.sample_rate))

        return segments

    def calculate_text_similarity(self, text1, text2):
        """Calcular similitud entre dos textos"""
        # Normalizar textos
        text1 = text1.lower().strip()
        text2 = text2.lower().strip()

        if not text1 or not text2:
            return 0.0

        # Usar Jaro-Winkler distance para similitud fonética
        similarity = jaro_winkler(text1, text2)

        return similarity

    def analyze_phonetic_similarity(self, reference, transcribed):
        """Análisis fonético simplificado"""
        # Simplificación: comparar palabras individuales
        ref_words = reference.lower().split()
        trans_words = transcribed.lower().split()

        if not ref_words or not trans_words:
            return 0.0

        # Calcular similitud promedio de palabras
        total_similarity = 0
        comparisons = 0

        for ref_word in ref_words:
            best_match = 0
            for trans_word in trans_words:
                similarity = jaro_winkler(ref_word, trans_word)
                best_match = max(best_match, similarity)

            total_similarity += best_match
            comparisons += 1

        return total_similarity / comparisons if comparisons > 0 else 0.0

    def calculate_overall_score(self, pronunciation, fluency, audio_quality):
        """Calcular puntuación general"""
        if pronunciation is None:
            pronunciation = 50
        if fluency is None:
            fluency = 50
        if audio_quality is None:
            audio_quality = 50

        # Aplicar pesos de evaluación
        overall = (
            pronunciation * self.evaluation_criteria['pronunciation'] +
            fluency * self.evaluation_criteria['fluency'] +
            audio_quality * 0.3 +  # Calidad de audio como factor base
            pronunciation * self.evaluation_criteria['accuracy']  # Precisión basada en pronunciación
        )

        return min(max(overall, 0), 100)

    def speak_text(self, text, rate=150):
        """Reproducir texto usando TTS"""
        def speak_thread():
            try:
                self.tts_engine.setProperty('rate', rate)
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                print(f"Error en TTS: {e}")

        threading.Thread(target=speak_thread, daemon=True).start()

    def save_recording(self, filename):
        """Guardar grabación actual a archivo"""
        if len(self.recording_data) == 0:
            return False

        try:
            # Guardar como WAV
            with wave.open(filename, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(self.audio_format))
                wf.setframerate(self.sample_rate)
                wf.writeframes(self.recording_data.tobytes())

            return True
        except Exception as e:
            print(f"Error guardando grabación: {e}")
            return False

    def load_reference_audio(self, filename):
        """Cargar audio de referencia para comparación"""
        try:
            # Cargar usando librosa para mejor compatibilidad
            audio_data, sr = librosa.load(filename, sr=self.sample_rate)

            # Convertir a formato compatible
            audio_int16 = (audio_data * 32767).astype(np.int16)

            return audio_int16
        except Exception as e:
            print(f"Error cargando audio de referencia: {e}")
            return None

    def compare_with_reference(self, reference_audio):
        """Comparar grabación actual con audio de referencia"""
        if len(self.recording_data) == 0 or reference_audio is None:
            return None

        try:
            # Normalizar longitudes
            min_length = min(len(self.recording_data), len(reference_audio))

            current_audio = self.recording_data[:min_length].astype(np.float32)
            ref_audio = reference_audio[:min_length].astype(np.float32)

            # Calcular correlación cruzada
            correlation = np.corrcoef(current_audio, ref_audio)[0, 1]

            # Calcular diferencia espectral
            current_fft = np.abs(np.fft.fft(current_audio))
            ref_fft = np.abs(np.fft.fft(ref_audio))

            spectral_similarity = 1 - np.mean(np.abs(current_fft - ref_fft)) / (np.mean(ref_fft) + 1e-8)

            # Combinar métricas
            overall_similarity = (correlation * 0.4 + spectral_similarity * 0.6) * 100

            return max(min(overall_similarity, 100), 0)

        except Exception as e:
            print(f"Error comparando con referencia: {e}")
            return None

    def generate_feedback(self, results):
        """Generar retroalimentación textual basada en resultados"""
        if not results:
            return "No se pudo analizar la grabación."

        feedback = []
        overall_score = results.get('overall_score', 0)

        # Evaluación general
        if overall_score >= 85:
            feedback.append("🌟 ¡Excelente! Tu pronunciación es muy clara.")
        elif overall_score >= 70:
            feedback.append("👍 Muy bien. Tu pronunciación es buena.")
        elif overall_score >= 50:
            feedback.append("👌 Aceptable. Hay margen para mejorar.")
        else:
            feedback.append("💪 Sigue practicando. Hay muchas oportunidades de mejora.")

        # Feedback específico
        pronunciation = results.get('pronunciation_score', 0)
        fluency = results.get('fluency_score', 0)
        audio_quality = results.get('audio_quality', 0)

        if pronunciation < 60:
            feedback.append("🎯 Enfócate en la pronunciación de las palabras.")

        if fluency < 60:
            feedback.append("⏱️ Trata de hablar de manera más fluida, sin tantas pausas.")

        if audio_quality < 60:
            feedback.append("🎤 Mejora la calidad del audio: acércate más al micrófono.")

        # Texto reconocido
        transcription = results.get('transcription', '')
        if transcription:
            feedback.append(f"📝 Texto reconocido: '{transcription}'")

        return "\n".join(feedback)

    def get_improvement_suggestions(self, results):
        """Obtener sugerencias específicas de mejora"""
        if not results:
            return []

        suggestions = []

        pronunciation = results.get('pronunciation_score', 0)
        fluency = results.get('fluency_score', 0)
        audio_quality = results.get('audio_quality', 0)

        if pronunciation < 70:
            suggestions.extend([
                "Practica pronunciando palabras lentamente",
                "Escucha audios nativos y repite",
                "Graba y compara con hablantes nativos",
                "Enfócate en sonidos difíciles específicos"
            ])

        if fluency < 70:
            suggestions.extend([
                "Lee en voz alta diariamente",
                "Practica trabalenguas",
                "Habla sin preocuparte por errores menores",
                "Practica con textos conocidos primero"
            ])

        if audio_quality < 70:
            suggestions.extend([
                "Graba en un lugar silencioso",
                "Mantén distancia constante del micrófono",
                "Habla con volumen adecuado",
                "Verifica configuración del micrófono"
            ])

        return suggestions

    # Métodos de interfaz
    def set_callbacks(self, status_callback=None, progress_callback=None, results_callback=None):
        """Establecer callbacks para actualizar UI"""
        self.status_callback = status_callback
        self.progress_callback = progress_callback
        self.results_callback = results_callback

    def update_status(self, message):
        """Actualizar estado"""
        print(f"[VoiceRecognition] {message}")
        if self.status_callback:
            self.status_callback(message)

    def update_progress(self, progress):
        """Actualizar progreso"""
        if self.progress_callback:
            self.progress_callback(progress)

    def cleanup(self):
        """Limpiar recursos"""
        try:
            if self.is_recording:
                self.stop_recording()

            self.audio.terminate()
            self.tts_engine.stop()
        except Exception as e:
            print(f"Error en cleanup: {e}")


# Interfaz gráfica para el sistema de reconocimiento de voz
class VoiceRecognitionInterface:
    def __init__(self, parent_window):
        self.parent = parent_window
        self.voice_system = VoiceRecognitionSystem()

        # Variables de UI
        self.recording_duration = tk.IntVar(value=5)
        self.reference_text = tk.StringVar(value="")
        self.current_results = None

        # Configurar callbacks
        self.voice_system.set_callbacks(
            status_callback=self.update_status,
            progress_callback=self.update_progress,
            results_callback=self.display_results
        )

        self.create_interface()

    def create_interface(self):
        """Crear interfaz de reconocimiento de voz"""
        # Frame principal
        voice_frame = ttk.LabelFrame(self.parent, text="🎤 Reconocimiento y Evaluación de Voz", padding="10")
        voice_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Configuración
        config_frame = ttk.Frame(voice_frame)
        config_frame.pack(fill="x", pady=5)

        # Selección de idioma
        lang_frame = ttk.Frame(config_frame)
        lang_frame.pack(fill="x", pady=2)

        ttk.Label(lang_frame, text="Idioma:").pack(side="left")
        self.language_combo = ttk.Combobox(lang_frame, values=list(self.voice_system.supported_languages.keys()))
        self.language_combo.pack(side="left", padx=5)
        self.language_combo.set("Español")
        self.language_combo.bind('<<ComboboxSelected>>', self.change_language)

        # Duración de grabación
        duration_frame = ttk.Frame(config_frame)
        duration_frame.pack(fill="x", pady=2)

        ttk.Label(duration_frame, text="Duración (seg):").pack(side="left")
        duration_spin = tk.Spinbox(duration_frame, from_=3, to=30, textvariable=self.recording_duration, width=5)
        duration_spin.pack(side="left", padx=5)

        # Texto de referencia
        ref_frame = ttk.Frame(voice_frame)
        ref_frame.pack(fill="x", pady=5)

        ttk.Label(ref_frame, text="Texto de referencia (opcional):").pack(anchor="w")
        self.ref_text_entry = tk.Entry(ref_frame, textvariable=self.reference_text, width=60)
        self.ref_text_entry.pack(fill="x", pady=2)

        # Botón para hablar el texto de referencia
        ttk.Button(ref_frame, text="🔊 Escuchar Referencia", command=self.speak_reference).pack(anchor="w", pady=2)

        # Controles de grabación
        controls_frame = ttk.Frame(voice_frame)
        controls_frame.pack(fill="x", pady=10)

        self.btn_record = ttk.Button(controls_frame, text="🔴 Grabar", command=self.start_recording)
        self.btn_record.pack(side="left", padx=5)

        self.btn_stop = ttk.Button(controls_frame, text="⏹️ Detener", command=self.stop_recording, state="disabled")
        self.btn_stop.pack(side="left", padx=5)

        self.btn_play_back = ttk.Button(controls_frame, text="▶️ Reproducir", command=self.play_recording, state="disabled")
        self.btn_play_back.pack(side="left", padx=5)

        self.btn_save = ttk.Button(controls_frame, text="💾 Guardar", command=self.save_recording, state="disabled")
        self.btn_save.pack(side="left", padx=5)

        # Barra de progreso
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(voice_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=5)

        # Estado
        self.status_label = ttk.Label(voice_frame, text="Listo para grabar")
        self.status_label.pack(anchor="w")

        # Resultados
        results_frame = ttk.LabelFrame(voice_frame, text="📊 Resultados del Análisis", padding="10")
        results_frame.pack(fill="both", expand=True, pady=10)

        # Métricas principales
        metrics_frame = ttk.Frame(results_frame)
        metrics_frame.pack(fill="x", pady=5)

        # Puntuaciones
        scores_frame = ttk.Frame(metrics_frame)
        scores_frame.pack(side="left", fill="both", expand=True)

        self.overall_score_label = ttk.Label(scores_frame, text="Puntuación General: -", font=("Arial", 12, "bold"))
        self.overall_score_label.pack(anchor="w")

        self.pronunciation_label = ttk.Label(scores_frame, text="Pronunciación: -")
        self.pronunciation_label.pack(anchor="w")

        self.fluency_label = ttk.Label(scores_frame, text="Fluidez: -")
        self.fluency_label.pack(anchor="w")

        self.quality_label = ttk.Label(scores_frame, text="Calidad de Audio: -")
        self.quality_label.pack(anchor="w")

        # Texto reconocido
        text_frame = ttk.Frame(results_frame)
        text_frame.pack(fill="both", expand=True, pady=5)

        ttk.Label(text_frame, text="Texto Reconocido:").pack(anchor="w")
        self.recognized_text = tk.Text(text_frame, height=3, wrap="word")
        self.recognized_text.pack(fill="both", expand=True)

        # Retroalimentación
        feedback_frame = ttk.Frame(results_frame)
        feedback_frame.pack(fill="both", expand=True, pady=5)

        ttk.Label(feedback_frame, text="Retroalimentación:").pack(anchor="w")
        self.feedback_text = tk.Text(feedback_frame, height=4, wrap="word")
        self.feedback_text.pack(fill="both", expand=True)

        # Sugerencias
        suggestions_frame = ttk.Frame(results_frame)
        suggestions_frame.pack(fill="both", expand=True, pady=5)

        ttk.Label(suggestions_frame, text="Sugerencias de Mejora:").pack(anchor="w")
        self.suggestions_text = tk.Text(suggestions_frame, height=3, wrap="word")
        self.suggestions_text.pack(fill="both", expand=True)

    def change_language(self, event):
        """Cambiar idioma de reconocimiento"""
        language = self.language_combo.get()
        self.voice_system.set_language(language)

    def start_recording(self):
        """Iniciar grabación"""
        duration = self.recording_duration.get()

        # Configurar UI
        self.btn_record.config(state="disabled")
        self.btn_stop.config(state="normal")
        self.btn_play_back.config(state="disabled")
        self.btn_save.config(state="disabled")

        # Limpiar resultados anteriores
        self.clear_results()

        # Iniciar grabación
        self.voice_system.start_recording(duration)

    def stop_recording(self):
        """Detener grabación"""
        self.voice_system.stop_recording()

        # Restaurar UI
        self.btn_record.config(state="normal")
        self.btn_stop.config(state="disabled")
        self.btn_play_back.config(state="normal")
        self.btn_save.config(state="normal")

    def play_recording(self):
        """Reproducir grabación (simplificado)"""
        if hasattr(self.voice_system, 'recording_data') and len(self.voice_system.recording_data) > 0:
            self.update_status("▶️ Reproduciendo grabación...")
            # Aquí se implementaría la reproducción real
            # Por simplicidad, solo mostramos el mensaje

    def save_recording(self):
        """Guardar grabación"""
        from tkinter import filedialog

        filename = filedialog.asksaveasfilename(
            defaultextension=".wav",
            filetypes=[("WAV files", "*.wav"), ("All files", "*.*")],
            title="Guardar grabación"
        )

        if filename:
            if self.voice_system.save_recording(filename):
                self.update_status(f"✅ Grabación guardada: {filename}")
            else:
                self.update_status("❌ Error guardando grabación")

    def speak_reference(self):
        """Hablar texto de referencia"""
        text = self.reference_text.get().strip()
        if text:
            self.voice_system.speak_text(text)
            self.update_status("🔊 Reproduciendo texto de referencia...")

    def clear_results(self):
        """Limpiar resultados anteriores"""
        self.overall_score_label.config(text="Puntuación General: -")
        self.pronunciation_label.config(text="Pronunciación: -")
        self.fluency_label.config(text="Fluidez: -")
        self.quality_label.config(text="Calidad de Audio: -")

        self.recognized_text.delete(1.0, tk.END)
        self.feedback_text.delete(1.0, tk.END)
        self.suggestions_text.delete(1.0, tk.END)

    def display_results(self, results):
        """Mostrar resultados del análisis"""
        self.current_results = results

        if not results:
            return

        # Actualizar puntuaciones
        overall = results.get('overall_score', 0)
        pronunciation = results.get('pronunciation_score', 0)
        fluency = results.get('fluency_score', 0)
        quality = results.get('audio_quality', 0)

        self.overall_score_label.config(text=f"Puntuación General: {overall:.1f}/100")
        self.pronunciation_label.config(text=f"Pronunciación: {pronunciation:.1f}/100")
        self.fluency_label.config(text=f"Fluidez: {fluency:.1f}/100")
        self.quality_label.config(text=f"Calidad de Audio: {quality:.1f}/100")

        # Colorear según puntuación
        color = "green" if overall >= 70 else "orange" if overall >= 50 else "red"
        self.overall_score_label.config(foreground=color)

        # Mostrar texto reconocido
        transcription = results.get('transcription', 'No se reconoció texto')
        self.recognized_text.delete(1.0, tk.END)
        self.recognized_text.insert(1.0, transcription)

        # Generar y mostrar retroalimentación
        feedback = self.voice_system.generate_feedback(results)
        self.feedback_text.delete(1.0, tk.END)
        self.feedback_text.insert(1.0, feedback)

        # Mostrar sugerencias
        suggestions = self.voice_system.get_improvement_suggestions(results)
        suggestions_text = "\n".join(f"• {suggestion}" for suggestion in suggestions)
        self.suggestions_text.delete(1.0, tk.END)
        self.suggestions_text.insert(1.0, suggestions_text)

    def update_status(self, message):
        """Actualizar etiqueta de estado"""
        self.status_label.config(text=message)

    def update_progress(self, progress):
        """Actualizar barra de progreso"""
        self.progress_var.set(progress)


if __name__ == "__main__":
    # Demo de la interfaz
    root = tk.Tk()
    root.title("Sistema de Reconocimiento de Voz")
    root.geometry("800x700")

    voice_interface = VoiceRecognitionInterface(root)

    def on_closing():
        voice_interface.voice_system.cleanup()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()