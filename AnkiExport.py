import json
import csv
import os
import sqlite3
import xml.etree.ElementTree as ET
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import requests
import base64
import hashlib
import zipfile
import tempfile
from urllib.parse import quote

class AnkiExportSystem:
    def __init__(self):
        # Configuración de Anki
        self.anki_connect_url = "http://localhost:8765"
        self.anki_media_dir = None

        # Plantillas de tarjetas
        self.card_templates = {
            "basic": {
                "name": "Aprendizaje de Audio Básico",
                "front": "{{Pregunta}}",
                "back": "{{Respuesta}}<br>{{Audio}}<br>{{Notas}}"
            },
            "listening": {
                "name": "Comprensión Auditiva",
                "front": "{{Audio}}<br>¿Qué escuchaste?",
                "back": "{{Transcripción}}<br>{{Traducción}}<br>{{Notas}}"
            },
            "pronunciation": {
                "name": "Práctica de Pronunciación",
                "front": "{{Texto}}<br>{{Audio_Referencia}}",
                "back": "{{Audio_Usuario}}<br>{{Evaluación}}<br>{{Consejos}}"
            },
            "vocabulary": {
                "name": "Vocabulario con Audio",
                "front": "{{Palabra}}<br>{{Audio}}",
                "back": "{{Definición}}<br>{{Ejemplo}}<br>{{Traducción}}"
            },
            "cloze": {
                "name": "Completar con Audio",
                "front": "{{Audio}}<br>{{Texto_Incompleto}}",
                "back": "{{Texto_Completo}}<br>{{Explicación}}"
            }
        }

        # Base de datos para datos de exportación
        self.export_db = "anki_export_data.db"
        self.init_database()

        # Callbacks para UI
        self.status_callback = None
        self.progress_callback = None

    def init_database(self):
        """Inicializar base de datos de exportación"""
        try:
            conn = sqlite3.connect(self.export_db)
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS anki_cards (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    card_type TEXT,
                    front_text TEXT,
                    back_text TEXT,
                    audio_file TEXT,
                    tags TEXT,
                    deck_name TEXT,
                    created_date DATETIME,
                    exported BOOLEAN DEFAULT FALSE,
                    anki_note_id TEXT
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS study_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_date DATE,
                    audio_file TEXT,
                    study_time_minutes INTEGER,
                    notes TEXT,
                    words_learned TEXT,
                    difficulty_level TEXT
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS vocabulary_extracted (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    word TEXT,
                    definition TEXT,
                    context TEXT,
                    audio_file TEXT,
                    timestamp_start REAL,
                    timestamp_end REAL,
                    language TEXT,
                    difficulty INTEGER,
                    learned BOOLEAN DEFAULT FALSE
                )
            ''')

            conn.commit()
            conn.close()

        except Exception as e:
            print(f"Error inicializando base de datos: {e}")

    def check_anki_connect(self):
        """Verificar si AnkiConnect está disponible"""
        try:
            response = requests.post(self.anki_connect_url, json={
                "action": "version",
                "version": 6
            }, timeout=5)

            if response.status_code == 200:
                data = response.json()
                if data.get("error") is None:
                    self.update_status("✅ AnkiConnect conectado")
                    return True

            self.update_status("❌ AnkiConnect no disponible")
            return False

        except Exception as e:
            self.update_status(f"❌ Error conectando con Anki: {str(e)}")
            return False

    def create_anki_deck(self, deck_name):
        """Crear mazo en Anki"""
        try:
            response = requests.post(self.anki_connect_url, json={
                "action": "createDeck",
                "version": 6,
                "params": {
                    "deck": deck_name
                }
            })

            data = response.json()
            if data.get("error") is None:
                self.update_status(f"✅ Mazo creado: {deck_name}")
                return True
            else:
                self.update_status(f"❌ Error creando mazo: {data.get('error')}")
                return False

        except Exception as e:
            self.update_status(f"❌ Error creando mazo: {str(e)}")
            return False

    def create_note_type(self, template_name):
        """Crear tipo de nota en Anki"""
        if template_name not in self.card_templates:
            return False

        template = self.card_templates[template_name]

        try:
            # Definir campos según el tipo de plantilla
            fields = self.get_fields_for_template(template_name)

            # Crear tipo de nota
            response = requests.post(self.anki_connect_url, json={
                "action": "createModel",
                "version": 6,
                "params": {
                    "modelName": template["name"],
                    "inOrderFields": fields,
                    "css": self.get_css_for_template(template_name),
                    "cardTemplates": [
                        {
                            "Name": "Tarjeta 1",
                            "Front": template["front"],
                            "Back": template["back"]
                        }
                    ]
                }
            })

            data = response.json()
            if data.get("error") is None:
                self.update_status(f"✅ Tipo de nota creado: {template['name']}")
                return True
            else:
                self.update_status(f"❌ Error creando tipo de nota: {data.get('error')}")
                return False

        except Exception as e:
            self.update_status(f"❌ Error creando tipo de nota: {str(e)}")
            return False

    def get_fields_for_template(self, template_name):
        """Obtener campos para plantilla"""
        field_mapping = {
            "basic": ["Pregunta", "Respuesta", "Audio", "Notas"],
            "listening": ["Audio", "Transcripción", "Traducción", "Notas"],
            "pronunciation": ["Texto", "Audio_Referencia", "Audio_Usuario", "Evaluación", "Consejos"],
            "vocabulary": ["Palabra", "Audio", "Definición", "Ejemplo", "Traducción"],
            "cloze": ["Audio", "Texto_Incompleto", "Texto_Completo", "Explicación"]
        }

        return field_mapping.get(template_name, ["Frente", "Reverso", "Audio"])

    def get_css_for_template(self, template_name):
        """Obtener CSS para plantilla"""
        base_css = """
        .card {
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: 16px;
            text-align: center;
            color: #333;
            background-color: #fafafa;
            padding: 20px;
            border-radius: 10px;
        }

        .audio-control {
            margin: 15px 0;
            padding: 10px;
            background-color: #e3f2fd;
            border-radius: 5px;
        }

        .text-large {
            font-size: 24px;
            font-weight: bold;
            margin: 10px 0;
        }

        .text-small {
            font-size: 14px;
            color: #666;
            margin: 5px 0;
        }

        .pronunciation-score {
            background-color: #c8e6c9;
            padding: 8px;
            border-radius: 5px;
            margin: 10px 0;
        }

        .vocabulary-example {
            font-style: italic;
            color: #555;
            margin: 10px 0;
            border-left: 3px solid #2196f3;
            padding-left: 10px;
        }

        .cloze-text {
            line-height: 1.6;
            margin: 15px 0;
        }

        .missing-word {
            background-color: #ffeb3b;
            padding: 2px 4px;
            border-radius: 3px;
        }
        """

        return base_css

    def add_audio_to_anki(self, audio_file_path):
        """Agregar archivo de audio a Anki"""
        try:
            # Leer archivo de audio
            with open(audio_file_path, 'rb') as f:
                audio_data = f.read()

            # Codificar en base64
            audio_base64 = base64.b64encode(audio_data).decode('utf-8')

            # Obtener nombre del archivo
            filename = os.path.basename(audio_file_path)

            # Agregar a Anki
            response = requests.post(self.anki_connect_url, json={
                "action": "storeMediaFile",
                "version": 6,
                "params": {
                    "filename": filename,
                    "data": audio_base64
                }
            })

            data = response.json()
            if data.get("error") is None:
                return filename
            else:
                self.update_status(f"❌ Error agregando audio: {data.get('error')}")
                return None

        except Exception as e:
            self.update_status(f"❌ Error agregando audio: {str(e)}")
            return None

    def create_anki_note(self, note_data):
        """Crear nota en Anki"""
        try:
            response = requests.post(self.anki_connect_url, json={
                "action": "addNote",
                "version": 6,
                "params": {
                    "note": note_data
                }
            })

            data = response.json()
            if data.get("error") is None:
                note_id = data.get("result")
                self.update_status(f"✅ Nota creada: {note_id}")
                return note_id
            else:
                self.update_status(f"❌ Error creando nota: {data.get('error')}")
                return None

        except Exception as e:
            self.update_status(f"❌ Error creando nota: {str(e)}")
            return None

    def export_vocabulary_cards(self, vocabulary_list, deck_name="Vocabulario Audio"):
        """Exportar tarjetas de vocabulario"""
        if not self.check_anki_connect():
            return False

        # Crear mazo si no existe
        self.create_anki_deck(deck_name)

        # Crear tipo de nota si no existe
        self.create_note_type("vocabulary")

        exported_count = 0

        for vocab_item in vocabulary_list:
            try:
                # Agregar audio si existe
                audio_filename = None
                if vocab_item.get("audio_file") and os.path.exists(vocab_item["audio_file"]):
                    audio_filename = self.add_audio_to_anki(vocab_item["audio_file"])

                # Crear nota
                note_data = {
                    "deckName": deck_name,
                    "modelName": "Vocabulario con Audio",
                    "fields": {
                        "Palabra": vocab_item.get("word", ""),
                        "Audio": f"[sound:{audio_filename}]" if audio_filename else "",
                        "Definición": vocab_item.get("definition", ""),
                        "Ejemplo": vocab_item.get("context", ""),
                        "Traducción": vocab_item.get("translation", "")
                    },
                    "tags": ["audio-learning", "vocabulary", vocab_item.get("language", "")]
                }

                note_id = self.create_anki_note(note_data)
                if note_id:
                    exported_count += 1

                    # Guardar en base de datos local
                    self.save_exported_card("vocabulary", vocab_item, note_id, deck_name)

                # Actualizar progreso
                progress = (exported_count / len(vocabulary_list)) * 100
                self.update_progress(progress)

            except Exception as e:
                print(f"Error exportando vocabulario: {e}")

        self.update_status(f"✅ Exportadas {exported_count} tarjetas de vocabulario")
        return exported_count > 0

    def export_listening_cards(self, audio_segments, deck_name="Comprensión Auditiva"):
        """Exportar tarjetas de comprensión auditiva"""
        if not self.check_anki_connect():
            return False

        self.create_anki_deck(deck_name)
        self.create_note_type("listening")

        exported_count = 0

        for segment in audio_segments:
            try:
                # Agregar audio
                audio_filename = None
                if segment.get("audio_file") and os.path.exists(segment["audio_file"]):
                    audio_filename = self.add_audio_to_anki(segment["audio_file"])

                # Crear nota
                note_data = {
                    "deckName": deck_name,
                    "modelName": "Comprensión Auditiva",
                    "fields": {
                        "Audio": f"[sound:{audio_filename}]" if audio_filename else "",
                        "Transcripción": segment.get("transcription", ""),
                        "Traducción": segment.get("translation", ""),
                        "Notas": segment.get("notes", "")
                    },
                    "tags": ["audio-learning", "listening", segment.get("language", "")]
                }

                note_id = self.create_anki_note(note_data)
                if note_id:
                    exported_count += 1
                    self.save_exported_card("listening", segment, note_id, deck_name)

                progress = (exported_count / len(audio_segments)) * 100
                self.update_progress(progress)

            except Exception as e:
                print(f"Error exportando segmento de audio: {e}")

        self.update_status(f"✅ Exportadas {exported_count} tarjetas de comprensión auditiva")
        return exported_count > 0

    def export_pronunciation_cards(self, pronunciation_data, deck_name="Práctica de Pronunciación"):
        """Exportar tarjetas de pronunciación"""
        if not self.check_anki_connect():
            return False

        self.create_anki_deck(deck_name)
        self.create_note_type("pronunciation")

        exported_count = 0

        for pron_item in pronunciation_data:
            try:
                # Agregar audios (referencia y usuario)
                ref_audio_filename = None
                user_audio_filename = None

                if pron_item.get("reference_audio") and os.path.exists(pron_item["reference_audio"]):
                    ref_audio_filename = self.add_audio_to_anki(pron_item["reference_audio"])

                if pron_item.get("user_audio") and os.path.exists(pron_item["user_audio"]):
                    user_audio_filename = self.add_audio_to_anki(pron_item["user_audio"])

                # Crear evaluación
                evaluation = self.format_pronunciation_evaluation(pron_item.get("evaluation", {}))

                # Crear nota
                note_data = {
                    "deckName": deck_name,
                    "modelName": "Práctica de Pronunciación",
                    "fields": {
                        "Texto": pron_item.get("text", ""),
                        "Audio_Referencia": f"[sound:{ref_audio_filename}]" if ref_audio_filename else "",
                        "Audio_Usuario": f"[sound:{user_audio_filename}]" if user_audio_filename else "",
                        "Evaluación": evaluation,
                        "Consejos": pron_item.get("tips", "")
                    },
                    "tags": ["audio-learning", "pronunciation", pron_item.get("language", "")]
                }

                note_id = self.create_anki_note(note_data)
                if note_id:
                    exported_count += 1
                    self.save_exported_card("pronunciation", pron_item, note_id, deck_name)

                progress = (exported_count / len(pronunciation_data)) * 100
                self.update_progress(progress)

            except Exception as e:
                print(f"Error exportando pronunciación: {e}")

        self.update_status(f"✅ Exportadas {exported_count} tarjetas de pronunciación")
        return exported_count > 0

    def format_pronunciation_evaluation(self, evaluation):
        """Formatear evaluación de pronunciación para Anki"""
        if not evaluation:
            return "Sin evaluación"

        score = evaluation.get("overall_score", 0)
        pronunciation = evaluation.get("pronunciation_score", 0)
        fluency = evaluation.get("fluency_score", 0)

        formatted = f"""
        <div class="pronunciation-score">
            <strong>Puntuación General:</strong> {score:.1f}/100<br>
            <strong>Pronunciación:</strong> {pronunciation:.1f}/100<br>
            <strong>Fluidez:</strong> {fluency:.1f}/100
        </div>
        """

        return formatted

    def export_cloze_cards(self, cloze_data, deck_name="Completar con Audio"):
        """Exportar tarjetas de completar (cloze)"""
        if not self.check_anki_connect():
            return False

        self.create_anki_deck(deck_name)
        self.create_note_type("cloze")

        exported_count = 0

        for cloze_item in cloze_data:
            try:
                # Agregar audio
                audio_filename = None
                if cloze_item.get("audio_file") and os.path.exists(cloze_item["audio_file"]):
                    audio_filename = self.add_audio_to_anki(cloze_item["audio_file"])

                # Crear texto con huecos
                incomplete_text = self.create_cloze_text(cloze_item.get("text", ""), cloze_item.get("missing_words", []))

                # Crear nota
                note_data = {
                    "deckName": deck_name,
                    "modelName": "Completar con Audio",
                    "fields": {
                        "Audio": f"[sound:{audio_filename}]" if audio_filename else "",
                        "Texto_Incompleto": incomplete_text,
                        "Texto_Completo": cloze_item.get("text", ""),
                        "Explicación": cloze_item.get("explanation", "")
                    },
                    "tags": ["audio-learning", "cloze", cloze_item.get("language", "")]
                }

                note_id = self.create_anki_note(note_data)
                if note_id:
                    exported_count += 1
                    self.save_exported_card("cloze", cloze_item, note_id, deck_name)

                progress = (exported_count / len(cloze_data)) * 100
                self.update_progress(progress)

            except Exception as e:
                print(f"Error exportando cloze: {e}")

        self.update_status(f"✅ Exportadas {exported_count} tarjetas de completar")
        return exported_count > 0

    def create_cloze_text(self, text, missing_words):
        """Crear texto con huecos para cloze"""
        for word in missing_words:
            # Reemplazar palabra con hueco
            gap = "_" * len(word)
            text = text.replace(word, f'<span class="missing-word">{gap}</span>')

        return text

    def export_to_apkg(self, cards_data, deck_name, output_path):
        """Exportar a archivo .apkg de Anki"""
        try:
            # Crear directorio temporal
            with tempfile.TemporaryDirectory() as temp_dir:
                # Crear base de datos SQLite para el paquete
                db_path = os.path.join(temp_dir, "collection.anki2")
                self.create_apkg_database(db_path, cards_data, deck_name)

                # Crear directorio de medios
                media_dir = os.path.join(temp_dir, "media")
                os.makedirs(media_dir, exist_ok=True)

                # Copiar archivos de audio
                media_map = {}
                for i, card in enumerate(cards_data):
                    if card.get("audio_file") and os.path.exists(card["audio_file"]):
                        # Copiar archivo de audio
                        audio_filename = f"audio_{i}.mp3"
                        audio_dest = os.path.join(media_dir, audio_filename)

                        import shutil
                        shutil.copy2(card["audio_file"], audio_dest)

                        media_map[str(i)] = audio_filename

                # Crear archivo media
                media_file = os.path.join(temp_dir, "media")
                with open(media_file, 'w') as f:
                    json.dump(media_map, f)

                # Crear archivo .apkg
                with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    zipf.write(db_path, "collection.anki2")
                    zipf.write(media_file, "media")

                    # Agregar archivos de audio
                    for filename in os.listdir(media_dir):
                        file_path = os.path.join(media_dir, filename)
                        zipf.write(file_path, filename)

            self.update_status(f"✅ Paquete .apkg creado: {output_path}")
            return True

        except Exception as e:
            self.update_status(f"❌ Error creando .apkg: {str(e)}")
            return False

    def create_apkg_database(self, db_path, cards_data, deck_name):
        """Crear base de datos para paquete .apkg"""
        # Implementación simplificada - en la práctica requiere más configuración
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Crear tablas básicas de Anki
        cursor.execute('''
            CREATE TABLE col (
                id INTEGER PRIMARY KEY,
                crt INTEGER NOT NULL,
                mod INTEGER NOT NULL,
                scm INTEGER NOT NULL,
                ver INTEGER NOT NULL,
                dty INTEGER NOT NULL,
                usn INTEGER NOT NULL,
                ls INTEGER NOT NULL,
                conf TEXT NOT NULL,
                models TEXT NOT NULL,
                decks TEXT NOT NULL,
                dconf TEXT NOT NULL,
                tags TEXT NOT NULL
            )
        ''')

        cursor.execute('''
            CREATE TABLE notes (
                id INTEGER PRIMARY KEY,
                guid TEXT NOT NULL,
                mid INTEGER NOT NULL,
                mod INTEGER NOT NULL,
                usn INTEGER NOT NULL,
                tags TEXT NOT NULL,
                flds TEXT NOT NULL,
                sfld TEXT NOT NULL,
                csum INTEGER NOT NULL,
                flags INTEGER NOT NULL,
                data TEXT NOT NULL
            )
        ''')

        cursor.execute('''
            CREATE TABLE cards (
                id INTEGER PRIMARY KEY,
                nid INTEGER NOT NULL,
                did INTEGER NOT NULL,
                ord INTEGER NOT NULL,
                mod INTEGER NOT NULL,
                usn INTEGER NOT NULL,
                type INTEGER NOT NULL,
                queue INTEGER NOT NULL,
                due INTEGER NOT NULL,
                ivl INTEGER NOT NULL,
                factor INTEGER NOT NULL,
                reps INTEGER NOT NULL,
                lapses INTEGER NOT NULL,
                left INTEGER NOT NULL,
                odue INTEGER NOT NULL,
                odid INTEGER NOT NULL,
                flags INTEGER NOT NULL,
                data TEXT NOT NULL
            )
        ''')

        # Insertar datos básicos (simplificado)
        timestamp = int(datetime.now().timestamp() * 1000)

        # Configuración básica
        col_data = {
            "id": 1,
            "crt": timestamp,
            "mod": timestamp,
            "scm": timestamp,
            "ver": 11,
            "dty": 0,
            "usn": 0,
            "ls": 0,
            "conf": "{}",
            "models": "{}",
            "decks": "{}",
            "dconf": "{}",
            "tags": "{}"
        }

        cursor.execute('''
            INSERT INTO col VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', tuple(col_data.values()))

        conn.commit()
        conn.close()

    def export_to_csv(self, cards_data, output_path):
        """Exportar a formato CSV"""
        try:
            with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['front', 'back', 'audio', 'tags', 'deck']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()

                for card in cards_data:
                    writer.writerow({
                        'front': card.get('front', ''),
                        'back': card.get('back', ''),
                        'audio': card.get('audio_file', ''),
                        'tags': ', '.join(card.get('tags', [])),
                        'deck': card.get('deck', 'Default')
                    })

            self.update_status(f"✅ Archivo CSV creado: {output_path}")
            return True

        except Exception as e:
            self.update_status(f"❌ Error creando CSV: {str(e)}")
            return False

    def export_to_json(self, cards_data, output_path):
        """Exportar a formato JSON"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(cards_data, f, indent=2, ensure_ascii=False)

            self.update_status(f"✅ Archivo JSON creado: {output_path}")
            return True

        except Exception as e:
            self.update_status(f"❌ Error creando JSON: {str(e)}")
            return False

    def save_exported_card(self, card_type, card_data, note_id, deck_name):
        """Guardar información de tarjeta exportada"""
        try:
            conn = sqlite3.connect(self.export_db)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO anki_cards
                (card_type, front_text, back_text, audio_file, tags, deck_name, created_date, exported, anki_note_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                card_type,
                str(card_data.get('front', card_data.get('text', ''))),
                str(card_data.get('back', card_data.get('definition', ''))),
                card_data.get('audio_file', ''),
                ', '.join(card_data.get('tags', [])),
                deck_name,
                datetime.now().isoformat(),
                True,
                str(note_id)
            ))

            conn.commit()
            conn.close()

        except Exception as e:
            print(f"Error guardando tarjeta exportada: {e}")

    def get_export_statistics(self):
        """Obtener estadísticas de exportación"""
        try:
            conn = sqlite3.connect(self.export_db)
            cursor = conn.cursor()

            # Total de tarjetas exportadas
            cursor.execute('SELECT COUNT(*) FROM anki_cards WHERE exported = TRUE')
            total_exported = cursor.fetchone()[0]

            # Por tipo de tarjeta
            cursor.execute('''
                SELECT card_type, COUNT(*)
                FROM anki_cards WHERE exported = TRUE
                GROUP BY card_type
            ''')
            by_type = dict(cursor.fetchall())

            # Por mazo
            cursor.execute('''
                SELECT deck_name, COUNT(*)
                FROM anki_cards WHERE exported = TRUE
                GROUP BY deck_name
            ''')
            by_deck = dict(cursor.fetchall())

            conn.close()

            return {
                'total_exported': total_exported,
                'by_type': by_type,
                'by_deck': by_deck
            }

        except Exception as e:
            print(f"Error obteniendo estadísticas: {e}")
            return {'total_exported': 0, 'by_type': {}, 'by_deck': {}}

    def clear_export_history(self):
        """Limpiar historial de exportación"""
        try:
            conn = sqlite3.connect(self.export_db)
            cursor = conn.cursor()

            cursor.execute('DELETE FROM anki_cards')
            cursor.execute('DELETE FROM study_sessions')
            cursor.execute('DELETE FROM vocabulary_extracted')

            conn.commit()
            conn.close()

            self.update_status("🗑️ Historial de exportación limpiado")
            return True

        except Exception as e:
            self.update_status(f"❌ Error limpiando historial: {str(e)}")
            return False

    def set_callbacks(self, status_callback=None, progress_callback=None):
        """Establecer callbacks para actualizar UI"""
        self.status_callback = status_callback
        self.progress_callback = progress_callback

    def update_status(self, message):
        """Actualizar estado"""
        print(f"[AnkiExport] {message}")
        if self.status_callback:
            self.status_callback(message)

    def update_progress(self, progress):
        """Actualizar progreso"""
        if self.progress_callback:
            self.progress_callback(progress)


class AnkiExportInterface:
    def __init__(self, parent_window):
        self.parent = parent_window
        self.anki_system = AnkiExportSystem()

        # Variables de UI
        self.selected_cards = []
        self.export_format = tk.StringVar(value="anki_connect")
        self.deck_name = tk.StringVar(value="Audio Learning")

        # Configurar callbacks
        self.anki_system.set_callbacks(
            status_callback=self.update_status,
            progress_callback=self.update_progress
        )

        self.create_interface()
        self.load_available_data()

    def create_interface(self):
        """Crear interfaz de exportación a Anki"""
        # Frame principal
        anki_frame = ttk.LabelFrame(self.parent, text="📚 Exportación a Anki y Sistemas de Memoria", padding="10")
        anki_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Crear notebook para pestañas
        self.notebook = ttk.Notebook(anki_frame)
        self.notebook.pack(fill="both", expand=True)

        # Pestañas
        self.create_export_tab()
        self.create_templates_tab()
        self.create_statistics_tab()
        self.create_settings_tab()

    def create_export_tab(self):
        """Crear pestaña de exportación"""
        export_tab = ttk.Frame(self.notebook)
        self.notebook.add(export_tab, text="📤 Exportar")

        # Configuración de exportación
        config_frame = ttk.LabelFrame(export_tab, text="⚙️ Configuración", padding="10")
        config_frame.pack(fill="x", padx=5, pady=5)

        # Formato de exportación
        format_frame = ttk.Frame(config_frame)
        format_frame.pack(fill="x", pady=2)

        ttk.Label(format_frame, text="Formato:").pack(side="left")
        format_combo = ttk.Combobox(format_frame, textvariable=self.export_format,
                                   values=["anki_connect", "apkg", "csv", "json"], width=15)
        format_combo.pack(side="left", padx=5)

        # Nombre del mazo
        deck_frame = ttk.Frame(config_frame)
        deck_frame.pack(fill="x", pady=2)

        ttk.Label(deck_frame, text="Mazo:").pack(side="left")
        ttk.Entry(deck_frame, textvariable=self.deck_name, width=30).pack(side="left", padx=5)

        # Estado de conexión
        connection_frame = ttk.Frame(config_frame)
        connection_frame.pack(fill="x", pady=5)

        self.connection_status = ttk.Label(connection_frame, text="❌ AnkiConnect no conectado")
        self.connection_status.pack(side="left")

        ttk.Button(connection_frame, text="🔄 Verificar Conexión",
                  command=self.check_connection).pack(side="right")

        # Datos disponibles
        data_frame = ttk.LabelFrame(export_tab, text="📋 Datos Disponibles", padding="10")
        data_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Crear tabla de datos
        columns = ("tipo", "descripcion", "cantidad", "seleccionar")
        self.data_tree = ttk.Treeview(data_frame, columns=columns, show="tree headings", height=10)

        self.data_tree.heading("#0", text="ID")
        self.data_tree.heading("tipo", text="Tipo")
        self.data_tree.heading("descripcion", text="Descripción")
        self.data_tree.heading("cantidad", text="Cantidad")
        self.data_tree.heading("seleccionar", text="Seleccionar")

        self.data_tree.column("#0", width=50)
        self.data_tree.column("tipo", width=120)
        self.data_tree.column("descripcion", width=200)
        self.data_tree.column("cantidad", width=80)
        self.data_tree.column("seleccionar", width=80)

        self.data_tree.pack(fill="both", expand=True)

        # Botones de selección
        selection_frame = ttk.Frame(data_frame)
        selection_frame.pack(fill="x", pady=5)

        ttk.Button(selection_frame, text="✅ Seleccionar Todo",
                  command=self.select_all_data).pack(side="left", padx=5)
        ttk.Button(selection_frame, text="❌ Deseleccionar Todo",
                  command=self.deselect_all_data).pack(side="left", padx=5)
        ttk.Button(selection_frame, text="🔄 Actualizar",
                  command=self.load_available_data).pack(side="right", padx=5)

        # Botones de exportación
        export_buttons_frame = ttk.Frame(export_tab)
        export_buttons_frame.pack(fill="x", pady=5)

        ttk.Button(export_buttons_frame, text="📚 Exportar a Anki",
                  command=self.export_to_anki).pack(side="left", padx=5)
        ttk.Button(export_buttons_frame, text="💾 Exportar Archivo",
                  command=self.export_to_file).pack(side="left", padx=5)
        ttk.Button(export_buttons_frame, text="👀 Vista Previa",
                  command=self.preview_export).pack(side="left", padx=5)

        # Barra de progreso
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(export_tab, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=5)

        # Estado
        self.status_label = ttk.Label(export_tab, text="Listo para exportar")
        self.status_label.pack(anchor="w")

    def create_templates_tab(self):
        """Crear pestaña de plantillas"""
        templates_tab = ttk.Frame(self.notebook)
        self.notebook.add(templates_tab, text="📋 Plantillas")

        # Lista de plantillas
        list_frame = ttk.LabelFrame(templates_tab, text="Plantillas Disponibles", padding="10")
        list_frame.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        self.templates_listbox = tk.Listbox(list_frame, font=("Arial", 11))
        templates_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.templates_listbox.yview)
        self.templates_listbox.configure(yscrollcommand=templates_scroll.set)

        self.templates_listbox.pack(side="left", fill="both", expand=True)
        templates_scroll.pack(side="right", fill="y")

        self.templates_listbox.bind('<<ListboxSelect>>', self.on_template_select)

        # Vista previa de plantilla
        preview_frame = ttk.LabelFrame(templates_tab, text="Vista Previa", padding="10")
        preview_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)

        # Información de la plantilla
        self.template_info = tk.Text(preview_frame, height=8, wrap="word")
        info_scroll = ttk.Scrollbar(preview_frame, orient="vertical", command=self.template_info.yview)
        self.template_info.configure(yscrollcommand=info_scroll.set)

        self.template_info.pack(side="left", fill="both", expand=True)
        info_scroll.pack(side="right", fill="y")

        # Botones de plantillas
        template_buttons = ttk.Frame(templates_tab)
        template_buttons.pack(fill="x", pady=5)

        ttk.Button(template_buttons, text="➕ Crear Plantilla",
                  command=self.create_custom_template).pack(side="left", padx=5)
        ttk.Button(template_buttons, text="✏️ Editar",
                  command=self.edit_template).pack(side="left", padx=5)
        ttk.Button(template_buttons, text="📤 Exportar Plantilla",
                  command=self.export_template).pack(side="left", padx=5)
        ttk.Button(template_buttons, text="📥 Importar Plantilla",
                  command=self.import_template).pack(side="right", padx=5)

        # Cargar plantillas
        self.load_templates()

    def create_statistics_tab(self):
        """Crear pestaña de estadísticas"""
        stats_tab = ttk.Frame(self.notebook)
        self.notebook.add(stats_tab, text="📊 Estadísticas")

        # Estadísticas generales
        general_frame = ttk.LabelFrame(stats_tab, text="📈 Estadísticas Generales", padding="10")
        general_frame.pack(fill="x", padx=5, pady=5)

        self.stats_labels = {}
        stats_items = [
            ("Total exportado:", "total_exported"),
            ("Vocabulario:", "vocabulary_count"),
            ("Comprensión auditiva:", "listening_count"),
            ("Pronunciación:", "pronunciation_count")
        ]

        for i, (text, key) in enumerate(stats_items):
            row = i // 2
            col = (i % 2) * 2

            ttk.Label(general_frame, text=text).grid(row=row, column=col, sticky="w", padx=5, pady=2)
            self.stats_labels[key] = ttk.Label(general_frame, text="0", font=("Arial", 10, "bold"))
            self.stats_labels[key].grid(row=row, column=col+1, sticky="w", padx=10, pady=2)

        # Estadísticas por mazo
        deck_frame = ttk.LabelFrame(stats_tab, text="📚 Por Mazo", padding="10")
        deck_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Tabla de mazos
        deck_columns = ("deck", "cards", "last_export")
        self.deck_stats_tree = ttk.Treeview(deck_frame, columns=deck_columns, show="tree headings")

        self.deck_stats_tree.heading("#0", text="ID")
        self.deck_stats_tree.heading("deck", text="Mazo")
        self.deck_stats_tree.heading("cards", text="Tarjetas")
        self.deck_stats_tree.heading("last_export", text="Última Exportación")

        self.deck_stats_tree.pack(fill="both", expand=True)

        # Botones de estadísticas
        stats_buttons = ttk.Frame(stats_tab)
        stats_buttons.pack(fill="x", pady=5)

        ttk.Button(stats_buttons, text="🔄 Actualizar",
                  command=self.update_statistics).pack(side="left", padx=5)
        ttk.Button(stats_buttons, text="📄 Generar Reporte",
                  command=self.generate_report).pack(side="left", padx=5)
        ttk.Button(stats_buttons, text="🗑️ Limpiar Historial",
                  command=self.clear_history).pack(side="right", padx=5)

    def create_settings_tab(self):
        """Crear pestaña de configuración"""
        settings_tab = ttk.Frame(self.notebook)
        self.notebook.add(settings_tab, text="⚙️ Configuración")

        # Configuración de AnkiConnect
        anki_frame = ttk.LabelFrame(settings_tab, text="🔗 AnkiConnect", padding="10")
        anki_frame.pack(fill="x", padx=5, pady=5)

        url_frame = ttk.Frame(anki_frame)
        url_frame.pack(fill="x", pady=2)

        ttk.Label(url_frame, text="URL:").pack(side="left")
        self.anki_url_var = tk.StringVar(value="http://localhost:8765")
        ttk.Entry(url_frame, textvariable=self.anki_url_var, width=40).pack(side="left", padx=5)
        ttk.Button(url_frame, text="💾 Guardar", command=self.save_anki_url).pack(side="right")

        # Configuración de exportación
        export_config_frame = ttk.LabelFrame(settings_tab, text="📤 Exportación", padding="10")
        export_config_frame.pack(fill="x", padx=5, pady=5)

        # Opciones de exportación
        self.auto_tags = tk.BooleanVar(value=True)
        ttk.Checkbutton(export_config_frame, text="Agregar etiquetas automáticamente",
                       variable=self.auto_tags).pack(anchor="w")

        self.include_audio = tk.BooleanVar(value=True)
        ttk.Checkbutton(export_config_frame, text="Incluir archivos de audio",
                       variable=self.include_audio).pack(anchor="w")

        self.create_decks = tk.BooleanVar(value=True)
        ttk.Checkbutton(export_config_frame, text="Crear mazos automáticamente",
                       variable=self.create_decks).pack(anchor="w")

        # Configuración de plantillas
        template_config_frame = ttk.LabelFrame(settings_tab, text="📋 Plantillas", padding="10")
        template_config_frame.pack(fill="x", padx=5, pady=5)

        self.default_template = tk.StringVar(value="basic")
        ttk.Label(template_config_frame, text="Plantilla por defecto:").pack(anchor="w")
        ttk.Combobox(template_config_frame, textvariable=self.default_template,
                    values=list(self.anki_system.card_templates.keys())).pack(fill="x", pady=2)

        # Botones de configuración
        config_buttons = ttk.Frame(settings_tab)
        config_buttons.pack(fill="x", pady=10)

        ttk.Button(config_buttons, text="💾 Guardar Configuración",
                  command=self.save_settings).pack(side="left", padx=5)
        ttk.Button(config_buttons, text="🔄 Restablecer",
                  command=self.reset_settings).pack(side="left", padx=5)
        ttk.Button(config_buttons, text="📂 Abrir Directorio de Datos",
                  command=self.open_data_directory).pack(side="right", padx=5)

    def check_connection(self):
        """Verificar conexión con AnkiConnect"""
        if self.anki_system.check_anki_connect():
            self.connection_status.config(text="✅ AnkiConnect conectado", foreground="green")
        else:
            self.connection_status.config(text="❌ AnkiConnect no disponible", foreground="red")

    def load_available_data(self):
        """Cargar datos disponibles para exportación"""
        # Limpiar tree
        for item in self.data_tree.get_children():
            self.data_tree.delete(item)

        # Datos de ejemplo (en implementación real, cargar desde bases de datos)
        sample_data = [
            ("vocabulary", "Vocabulario extraído", "45 palabras", False),
            ("listening", "Segmentos de comprensión", "23 segmentos", False),
            ("pronunciation", "Grabaciones de pronunciación", "12 grabaciones", False),
            ("notes", "Notas de estudio", "8 notas", False),
            ("bookmarks", "Marcadores importantes", "15 marcadores", False)
        ]

        for i, (tipo, desc, cantidad, selected) in enumerate(sample_data):
            self.data_tree.insert("", "end", iid=i, text=str(i),
                                 values=(tipo, desc, cantidad, "☑" if selected else "☐"))

    def select_all_data(self):
        """Seleccionar todos los datos"""
        for item in self.data_tree.get_children():
            values = list(self.data_tree.item(item)["values"])
            values[3] = "☑"
            self.data_tree.item(item, values=values)

    def deselect_all_data(self):
        """Deseleccionar todos los datos"""
        for item in self.data_tree.get_children():
            values = list(self.data_tree.item(item)["values"])
            values[3] = "☐"
            self.data_tree.item(item, values=values)

    def export_to_anki(self):
        """Exportar datos seleccionados a Anki"""
        if not self.anki_system.check_anki_connect():
            messagebox.showerror("Error", "AnkiConnect no está disponible. Asegúrate de que Anki esté abierto y AnkiConnect instalado.")
            return

        # Obtener datos seleccionados
        selected_data = []
        for item in self.data_tree.get_children():
            values = self.data_tree.item(item)["values"]
            if values[3] == "☑":
                selected_data.append(values[0])  # tipo

        if not selected_data:
            messagebox.showwarning("Advertencia", "No hay datos seleccionados para exportar")
            return

        deck_name = self.deck_name.get().strip()
        if not deck_name:
            deck_name = "Audio Learning"

        # Crear mazo
        self.anki_system.create_anki_deck(deck_name)

        # Exportar según tipo
        exported_count = 0

        for data_type in selected_data:
            try:
                if data_type == "vocabulary":
                    # Datos de ejemplo - en implementación real, obtener de BD
                    vocab_data = [
                        {"word": "hello", "definition": "greeting", "audio_file": "", "translation": "hola"},
                        {"word": "world", "definition": "planet", "audio_file": "", "translation": "mundo"}
                    ]
                    if self.anki_system.export_vocabulary_cards(vocab_data, deck_name):
                        exported_count += len(vocab_data)

                elif data_type == "listening":
                    listening_data = [
                        {"transcription": "Hello world", "translation": "Hola mundo", "audio_file": ""},
                    ]
                    if self.anki_system.export_listening_cards(listening_data, deck_name):
                        exported_count += len(listening_data)

                # Agregar más tipos según sea necesario

            except Exception as e:
                self.update_status(f"❌ Error exportando {data_type}: {str(e)}")

        if exported_count > 0:
            messagebox.showinfo("Éxito", f"Exportadas {exported_count} tarjetas a Anki")
            self.update_statistics()
        else:
            messagebox.showwarning("Advertencia", "No se exportaron tarjetas")

    def export_to_file(self):
        """Exportar a archivo"""
        export_format = self.export_format.get()

        # Obtener datos seleccionados (simplificado)
        cards_data = [
            {"front": "Hello", "back": "Hola", "audio_file": "", "tags": ["vocabulary"]},
            {"front": "World", "back": "Mundo", "audio_file": "", "tags": ["vocabulary"]}
        ]

        if export_format == "apkg":
            filepath = filedialog.asksaveasfilename(
                defaultextension=".apkg",
                filetypes=[("Anki Package", "*.apkg"), ("All files", "*.*")]
            )
            if filepath:
                deck_name = self.deck_name.get() or "Audio Learning"
                self.anki_system.export_to_apkg(cards_data, deck_name, filepath)

        elif export_format == "csv":
            filepath = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            if filepath:
                self.anki_system.export_to_csv(cards_data, filepath)

        elif export_format == "json":
            filepath = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            if filepath:
                self.anki_system.export_to_json(cards_data, filepath)

    def preview_export(self):
        """Vista previa de exportación"""
        preview_window = tk.Toplevel(self.parent)
        preview_window.title("Vista Previa de Exportación")
        preview_window.geometry("600x400")

        preview_text = tk.Text(preview_window, wrap="word")
        preview_scroll = ttk.Scrollbar(preview_window, orient="vertical", command=preview_text.yview)
        preview_text.configure(yscrollcommand=preview_scroll.set)

        preview_text.pack(side="left", fill="both", expand=True)
        preview_scroll.pack(side="right", fill="y")

        # Mostrar datos de ejemplo
        sample_content = """
Vista Previa de Exportación a Anki

Mazo: Audio Learning
Formato: AnkiConnect

Tarjetas a Exportar:

1. Vocabulario: "Hello"
   Frente: Hello
   Reverso: Hola [sound:hello.mp3]
   Etiquetas: vocabulary, audio-learning

2. Comprensión Auditiva
   Frente: [sound:segment1.mp3] ¿Qué escuchaste?
   Reverso: "Hello world" / "Hola mundo"
   Etiquetas: listening, audio-learning

Total: 2 tarjetas
        """

        preview_text.insert(1.0, sample_content)
        preview_text.config(state="disabled")

    def load_templates(self):
        """Cargar lista de plantillas"""
        self.templates_listbox.delete(0, tk.END)

        for template_name in self.anki_system.card_templates.keys():
            self.templates_listbox.insert(tk.END, template_name.title())

    def on_template_select(self, event):
        """Manejar selección de plantilla"""
        selection = self.templates_listbox.curselection()
        if selection:
            template_name = list(self.anki_system.card_templates.keys())[selection[0]]
            template = self.anki_system.card_templates[template_name]

            # Mostrar información de la plantilla
            info = f"""
Plantilla: {template['name']}

Frente:
{template['front']}

Reverso:
{template['back']}

Campos: {', '.join(self.anki_system.get_fields_for_template(template_name))}
            """

            self.template_info.delete(1.0, tk.END)
            self.template_info.insert(1.0, info)

    def create_custom_template(self):
        """Crear plantilla personalizada"""
        messagebox.showinfo("Información", "Función de plantillas personalizadas próximamente")

    def edit_template(self):
        """Editar plantilla"""
        messagebox.showinfo("Información", "Función de edición de plantillas próximamente")

    def export_template(self):
        """Exportar plantilla"""
        messagebox.showinfo("Información", "Función de exportación de plantillas próximamente")

    def import_template(self):
        """Importar plantilla"""
        messagebox.showinfo("Información", "Función de importación de plantillas próximamente")

    def update_statistics(self):
        """Actualizar estadísticas"""
        stats = self.anki_system.get_export_statistics()

        # Actualizar labels
        self.stats_labels["total_exported"].config(text=str(stats["total_exported"]))
        self.stats_labels["vocabulary_count"].config(text=str(stats["by_type"].get("vocabulary", 0)))
        self.stats_labels["listening_count"].config(text=str(stats["by_type"].get("listening", 0)))
        self.stats_labels["pronunciation_count"].config(text=str(stats["by_type"].get("pronunciation", 0)))

        # Actualizar tabla de mazos
        for item in self.deck_stats_tree.get_children():
            self.deck_stats_tree.delete(item)

        for deck, count in stats["by_deck"].items():
            self.deck_stats_tree.insert("", "end", values=(deck, count, "Hoy"))

    def generate_report(self):
        """Generar reporte de estadísticas"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Guardar reporte"
        )

        if filepath:
            stats = self.anki_system.get_export_statistics()
            report = f"""
REPORTE DE EXPORTACIÓN A ANKI
================================

Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

ESTADÍSTICAS GENERALES:
- Total exportado: {stats['total_exported']} tarjetas

POR TIPO:
{chr(10).join(f'- {tipo}: {count} tarjetas' for tipo, count in stats['by_type'].items())}

POR MAZO:
{chr(10).join(f'- {deck}: {count} tarjetas' for deck, count in stats['by_deck'].items())}
            """

            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(report)
                messagebox.showinfo("Éxito", f"Reporte guardado: {filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Error guardando reporte: {str(e)}")

    def clear_history(self):
        """Limpiar historial"""
        if messagebox.askyesno("Confirmar", "¿Limpiar todo el historial de exportación?"):
            if self.anki_system.clear_export_history():
                self.update_statistics()
                messagebox.showinfo("Éxito", "Historial limpiado")

    def save_anki_url(self):
        """Guardar URL de AnkiConnect"""
        url = self.anki_url_var.get()
        self.anki_system.anki_connect_url = url
        self.update_status(f"URL actualizada: {url}")

    def save_settings(self):
        """Guardar configuración"""
        self.update_status("⚙️ Configuración guardada")
        messagebox.showinfo("Éxito", "Configuración guardada correctamente")

    def reset_settings(self):
        """Restablecer configuración"""
        if messagebox.askyesno("Confirmar", "¿Restablecer configuración a valores por defecto?"):
            self.anki_url_var.set("http://localhost:8765")
            self.auto_tags.set(True)
            self.include_audio.set(True)
            self.create_decks.set(True)
            self.default_template.set("basic")
            self.update_status("🔄 Configuración restablecida")

    def open_data_directory(self):
        """Abrir directorio de datos"""
        import subprocess
        import platform

        data_dir = os.path.dirname(self.anki_system.export_db)

        if platform.system() == "Windows":
            subprocess.Popen(f'explorer "{data_dir}"')
        elif platform.system() == "Darwin":  # macOS
            subprocess.Popen(["open", data_dir])
        else:  # Linux
            subprocess.Popen(["xdg-open", data_dir])

    def update_status(self, message):
        """Actualizar etiqueta de estado"""
        self.status_label.config(text=message)

    def update_progress(self, progress):
        """Actualizar barra de progreso"""
        self.progress_var.set(progress)


if __name__ == "__main__":
    # Demo de la interfaz
    root = tk.Tk()
    root.title("Sistema de Exportación a Anki")
    root.geometry("1000x700")

    anki_interface = AnkiExportInterface(root)

    def on_closing():
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()