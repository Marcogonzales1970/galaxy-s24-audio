"""
Sistema de Descarga de Audio desde YouTube y Spotify
Permite descargar contenido de audio desde plataformas de streaming para estudio
"""

import os
import re
import json
import time
import threading
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from urllib.parse import urlparse, parse_qs
import requests
from pydub import AudioSegment
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials


class DownloadSystem:
    def __init__(self, master=None):
        self.master = master or tk.Tk()
        self.download_history = []
        self.current_downloads = {}
        self.download_queue = []
        self.config = self.load_config()

        self.setup_ui()
        self.load_history()

    def load_config(self):
        config_file = "download_config.json"
        default_config = {
            "download_path": os.path.join(os.getcwd(), "downloads"),
            "audio_format": "mp3",
            "audio_quality": "320k",
            "spotify_client_id": "",
            "spotify_client_secret": "",
            "youtube_format": "mp3",
            "concurrent_downloads": 3,
            "auto_convert": True,
            "create_playlists": True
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
            with open("download_config.json", 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando configuración: {e}")

    def setup_ui(self):
        self.master.title("Sistema de Descarga de Audio - YouTube & Spotify")
        self.master.geometry("900x700")

        # Notebook principal
        self.notebook = ttk.Notebook(self.master)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Pestaña de descarga
        self.download_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.download_frame, text="Descargar")
        self.setup_download_tab()

        # Pestaña de configuración
        self.config_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.config_frame, text="Configuración")
        self.setup_config_tab()

        # Pestaña de historial
        self.history_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.history_frame, text="Historial")
        self.setup_history_tab()

        # Pestaña de conversión
        self.convert_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.convert_frame, text="Conversión")
        self.setup_convert_tab()

    def setup_download_tab(self):
        # URL input
        url_frame = ttk.LabelFrame(self.download_frame, text="URL de descarga")
        url_frame.pack(fill=tk.X, padx=10, pady=5)

        self.url_entry = tk.Entry(url_frame, width=60)
        self.url_entry.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.X, expand=True)

        detect_btn = ttk.Button(url_frame, text="Detectar", command=self.detect_url_type)
        detect_btn.pack(side=tk.RIGHT, padx=5, pady=5)

        # Información del contenido
        info_frame = ttk.LabelFrame(self.download_frame, text="Información del contenido")
        info_frame.pack(fill=tk.X, padx=10, pady=5)

        self.info_text = tk.Text(info_frame, height=6, state=tk.DISABLED)
        self.info_text.pack(fill=tk.BOTH, padx=5, pady=5)

        # Opciones de descarga
        options_frame = ttk.LabelFrame(self.download_frame, text="Opciones de descarga")
        options_frame.pack(fill=tk.X, padx=10, pady=5)

        row1 = ttk.Frame(options_frame)
        row1.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(row1, text="Formato:").pack(side=tk.LEFT)
        self.format_var = tk.StringVar(value=self.config.get("audio_format", "mp3"))
        format_combo = ttk.Combobox(row1, textvariable=self.format_var,
                                   values=["mp3", "wav", "flac", "aac", "ogg"], width=10)
        format_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(row1, text="Calidad:").pack(side=tk.LEFT, padx=(20,5))
        self.quality_var = tk.StringVar(value=self.config.get("audio_quality", "320k"))
        quality_combo = ttk.Combobox(row1, textvariable=self.quality_var,
                                    values=["128k", "192k", "256k", "320k"], width=10)
        quality_combo.pack(side=tk.LEFT, padx=5)

        row2 = ttk.Frame(options_frame)
        row2.pack(fill=tk.X, padx=5, pady=2)

        self.playlist_var = tk.BooleanVar(value=self.config.get("create_playlists", True))
        ttk.Checkbutton(row2, text="Descargar playlist completa",
                       variable=self.playlist_var).pack(side=tk.LEFT)

        self.convert_var = tk.BooleanVar(value=self.config.get("auto_convert", True))
        ttk.Checkbutton(row2, text="Convertir automáticamente",
                       variable=self.convert_var).pack(side=tk.LEFT, padx=(20,0))

        # Botones de acción
        action_frame = ttk.Frame(self.download_frame)
        action_frame.pack(fill=tk.X, padx=10, pady=10)

        download_btn = ttk.Button(action_frame, text="Descargar", command=self.start_download)
        download_btn.pack(side=tk.LEFT, padx=5)

        queue_btn = ttk.Button(action_frame, text="Añadir a cola", command=self.add_to_queue)
        queue_btn.pack(side=tk.LEFT, padx=5)

        clear_btn = ttk.Button(action_frame, text="Limpiar", command=self.clear_download_info)
        clear_btn.pack(side=tk.LEFT, padx=5)

        # Progress frame
        progress_frame = ttk.LabelFrame(self.download_frame, text="Progreso de descarga")
        progress_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.progress_text = tk.Text(progress_frame, height=8)
        progress_scroll = ttk.Scrollbar(progress_frame, orient=tk.VERTICAL, command=self.progress_text.yview)
        self.progress_text.configure(yscrollcommand=progress_scroll.set)

        self.progress_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        progress_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def setup_config_tab(self):
        # Configuración general
        general_frame = ttk.LabelFrame(self.config_frame, text="Configuración general")
        general_frame.pack(fill=tk.X, padx=10, pady=5)

        # Carpeta de descarga
        path_frame = ttk.Frame(general_frame)
        path_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(path_frame, text="Carpeta de descarga:").pack(side=tk.LEFT)
        self.path_var = tk.StringVar(value=self.config.get("download_path", ""))
        path_entry = tk.Entry(path_frame, textvariable=self.path_var, width=40)
        path_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        browse_btn = ttk.Button(path_frame, text="Explorar", command=self.browse_download_path)
        browse_btn.pack(side=tk.RIGHT, padx=5)

        # Configuración de Spotify
        spotify_frame = ttk.LabelFrame(self.config_frame, text="Configuración de Spotify API")
        spotify_frame.pack(fill=tk.X, padx=10, pady=5)

        client_frame = ttk.Frame(spotify_frame)
        client_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(client_frame, text="Client ID:").pack(side=tk.LEFT)
        self.spotify_id_var = tk.StringVar(value=self.config.get("spotify_client_id", ""))
        id_entry = tk.Entry(client_frame, textvariable=self.spotify_id_var, width=50)
        id_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        secret_frame = ttk.Frame(spotify_frame)
        secret_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(secret_frame, text="Client Secret:").pack(side=tk.LEFT)
        self.spotify_secret_var = tk.StringVar(value=self.config.get("spotify_client_secret", ""))
        secret_entry = tk.Entry(secret_frame, textvariable=self.spotify_secret_var, width=50, show="*")
        secret_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        test_btn = ttk.Button(spotify_frame, text="Probar conexión", command=self.test_spotify_connection)
        test_btn.pack(pady=5)

        # Configuración avanzada
        advanced_frame = ttk.LabelFrame(self.config_frame, text="Configuración avanzada")
        advanced_frame.pack(fill=tk.X, padx=10, pady=5)

        concurrent_frame = ttk.Frame(advanced_frame)
        concurrent_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(concurrent_frame, text="Descargas simultáneas:").pack(side=tk.LEFT)
        self.concurrent_var = tk.IntVar(value=self.config.get("concurrent_downloads", 3))
        concurrent_spin = ttk.Spinbox(concurrent_frame, from_=1, to=10, textvariable=self.concurrent_var, width=10)
        concurrent_spin.pack(side=tk.LEFT, padx=5)

        # Botones de configuración
        config_action_frame = ttk.Frame(self.config_frame)
        config_action_frame.pack(fill=tk.X, padx=10, pady=10)

        save_config_btn = ttk.Button(config_action_frame, text="Guardar configuración", command=self.save_configuration)
        save_config_btn.pack(side=tk.LEFT, padx=5)

        reset_config_btn = ttk.Button(config_action_frame, text="Restablecer", command=self.reset_configuration)
        reset_config_btn.pack(side=tk.LEFT, padx=5)

    def setup_history_tab(self):
        # Lista de historial
        history_list_frame = ttk.LabelFrame(self.history_frame, text="Historial de descargas")
        history_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Treeview para historial
        columns = ("Fecha", "Tipo", "Título", "Estado", "Ruta")
        self.history_tree = ttk.Treeview(history_list_frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=150)

        history_scroll = ttk.Scrollbar(history_list_frame, orient=tk.VERTICAL, command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=history_scroll.set)

        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        history_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Botones de historial
        history_action_frame = ttk.Frame(self.history_frame)
        history_action_frame.pack(fill=tk.X, padx=10, pady=5)

        refresh_btn = ttk.Button(history_action_frame, text="Actualizar", command=self.refresh_history)
        refresh_btn.pack(side=tk.LEFT, padx=5)

        open_btn = ttk.Button(history_action_frame, text="Abrir ubicación", command=self.open_file_location)
        open_btn.pack(side=tk.LEFT, padx=5)

        clear_history_btn = ttk.Button(history_action_frame, text="Limpiar historial", command=self.clear_history)
        clear_history_btn.pack(side=tk.LEFT, padx=5)

        export_btn = ttk.Button(history_action_frame, text="Exportar", command=self.export_history)
        export_btn.pack(side=tk.LEFT, padx=5)

    def setup_convert_tab(self):
        # Conversión de archivos
        convert_input_frame = ttk.LabelFrame(self.convert_frame, text="Archivo a convertir")
        convert_input_frame.pack(fill=tk.X, padx=10, pady=5)

        file_frame = ttk.Frame(convert_input_frame)
        file_frame.pack(fill=tk.X, padx=5, pady=5)

        self.convert_file_var = tk.StringVar()
        file_entry = tk.Entry(file_frame, textvariable=self.convert_file_var, width=50)
        file_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        browse_file_btn = ttk.Button(file_frame, text="Explorar", command=self.browse_convert_file)
        browse_file_btn.pack(side=tk.RIGHT, padx=5)

        # Opciones de conversión
        convert_options_frame = ttk.LabelFrame(self.convert_frame, text="Opciones de conversión")
        convert_options_frame.pack(fill=tk.X, padx=10, pady=5)

        format_row = ttk.Frame(convert_options_frame)
        format_row.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(format_row, text="Formato de salida:").pack(side=tk.LEFT)
        self.convert_format_var = tk.StringVar(value="mp3")
        convert_format_combo = ttk.Combobox(format_row, textvariable=self.convert_format_var,
                                          values=["mp3", "wav", "flac", "aac", "ogg"], width=10)
        convert_format_combo.pack(side=tk.LEFT, padx=5)

        quality_row = ttk.Frame(convert_options_frame)
        quality_row.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(quality_row, text="Calidad:").pack(side=tk.LEFT)
        self.convert_quality_var = tk.StringVar(value="320k")
        convert_quality_combo = ttk.Combobox(quality_row, textvariable=self.convert_quality_var,
                                           values=["128k", "192k", "256k", "320k"], width=10)
        convert_quality_combo.pack(side=tk.LEFT, padx=5)

        # Botones de conversión
        convert_action_frame = ttk.Frame(self.convert_frame)
        convert_action_frame.pack(fill=tk.X, padx=10, pady=10)

        convert_btn = ttk.Button(convert_action_frame, text="Convertir", command=self.convert_file)
        convert_btn.pack(side=tk.LEFT, padx=5)

        batch_convert_btn = ttk.Button(convert_action_frame, text="Conversión por lotes", command=self.batch_convert)
        batch_convert_btn.pack(side=tk.LEFT, padx=5)

        # Progress de conversión
        convert_progress_frame = ttk.LabelFrame(self.convert_frame, text="Progreso de conversión")
        convert_progress_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.convert_progress_text = tk.Text(convert_progress_frame, height=8)
        convert_scroll = ttk.Scrollbar(convert_progress_frame, orient=tk.VERTICAL,
                                     command=self.convert_progress_text.yview)
        self.convert_progress_text.configure(yscrollcommand=convert_scroll.set)

        self.convert_progress_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        convert_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def detect_url_type(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Advertencia", "Ingrese una URL")
            return

        self.log_progress("Detectando tipo de URL...")

        if "youtube.com" in url or "youtu.be" in url:
            self.get_youtube_info(url)
        elif "spotify.com" in url:
            self.get_spotify_info(url)
        else:
            self.log_progress("URL no reconocida. Probando con YouTube...")
            self.get_youtube_info(url)

    def get_youtube_info(self, url):
        try:
            import yt_dlp

            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)

                info_text = f"Tipo: YouTube\n"
                info_text += f"Título: {info.get('title', 'N/A')}\n"
                info_text += f"Duración: {self.format_duration(info.get('duration', 0))}\n"
                info_text += f"Canal: {info.get('uploader', 'N/A')}\n"

                if 'entries' in info:
                    info_text += f"Playlist: {len(info['entries'])} videos\n"

                self.update_info_display(info_text)
                self.current_info = info
                self.log_progress("Información de YouTube obtenida correctamente")

        except Exception as e:
            self.log_progress(f"Error obteniendo información de YouTube: {str(e)}")
            messagebox.showerror("Error", f"No se pudo obtener información del video: {str(e)}")

    def get_spotify_info(self, url):
        try:
            if not self.config.get("spotify_client_id") or not self.config.get("spotify_client_secret"):
                messagebox.showwarning("Configuración", "Configure las credenciales de Spotify API")
                return

            spotify = spotipy.Spotify(client_credentials_manager=SpotifyClientCredentials(
                client_id=self.config["spotify_client_id"],
                client_secret=self.config["spotify_client_secret"]
            ))

            track_id = self.extract_spotify_id(url)
            if track_id:
                track = spotify.track(track_id)

                info_text = f"Tipo: Spotify\n"
                info_text += f"Título: {track['name']}\n"
                info_text += f"Artista: {', '.join([artist['name'] for artist in track['artists']])}\n"
                info_text += f"Álbum: {track['album']['name']}\n"
                info_text += f"Duración: {self.format_duration(track['duration_ms'] // 1000)}\n"

                self.update_info_display(info_text)
                self.current_info = track
                self.log_progress("Información de Spotify obtenida correctamente")

        except Exception as e:
            self.log_progress(f"Error obteniendo información de Spotify: {str(e)}")
            messagebox.showerror("Error", f"No se pudo obtener información de Spotify: {str(e)}")

    def extract_spotify_id(self, url):
        pattern = r'track/([a-zA-Z0-9]+)'
        match = re.search(pattern, url)
        return match.group(1) if match else None

    def format_duration(self, seconds):
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"

    def update_info_display(self, text):
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, text)
        self.info_text.config(state=tk.DISABLED)

    def log_progress(self, message):
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"

        self.progress_text.insert(tk.END, log_message)
        self.progress_text.see(tk.END)
        self.master.update_idletasks()

    def start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Advertencia", "Ingrese una URL")
            return

        if not hasattr(self, 'current_info'):
            self.detect_url_type()
            if not hasattr(self, 'current_info'):
                return

        download_thread = threading.Thread(target=self.download_content, args=(url,))
        download_thread.daemon = True
        download_thread.start()

    def download_content(self, url):
        try:
            if "youtube.com" in url or "youtu.be" in url:
                self.download_youtube(url)
            elif "spotify.com" in url:
                self.log_progress("Spotify requiere servicios externos para descarga de audio")
                messagebox.showinfo("Información",
                    "Para Spotify, este sistema puede obtener metadatos.\n"
                    "La descarga de audio requiere servicios de terceros.")
            else:
                self.download_youtube(url)

        except Exception as e:
            self.log_progress(f"Error en descarga: {str(e)}")
            messagebox.showerror("Error", f"Error durante la descarga: {str(e)}")

    def download_youtube(self, url):
        try:
            import yt_dlp

            download_path = self.config.get("download_path", "downloads")
            os.makedirs(download_path, exist_ok=True)

            format_ext = self.format_var.get()
            quality = self.quality_var.get()

            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': os.path.join(download_path, '%(title)s.%(ext)s'),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': format_ext,
                    'preferredquality': quality.replace('k', ''),
                }],
                'progress_hooks': [self.download_progress_hook],
            }

            if self.playlist_var.get():
                ydl_opts['noplaylist'] = False
            else:
                ydl_opts['noplaylist'] = True

            self.log_progress("Iniciando descarga de YouTube...")

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            self.log_progress("Descarga completada exitosamente")
            self.add_to_history(url, "YouTube", "Completado")

        except Exception as e:
            self.log_progress(f"Error en descarga de YouTube: {str(e)}")
            raise e

    def download_progress_hook(self, d):
        if d['status'] == 'downloading':
            if 'total_bytes' in d:
                percent = (d['downloaded_bytes'] / d['total_bytes']) * 100
                self.log_progress(f"Descargando: {percent:.1f}% - {d.get('filename', '')}")
            else:
                self.log_progress(f"Descargando: {d['downloaded_bytes']} bytes")
        elif d['status'] == 'finished':
            self.log_progress(f"Descarga terminada: {d.get('filename', '')}")

    def add_to_queue(self):
        url = self.url_entry.get().strip()
        if url and hasattr(self, 'current_info'):
            self.download_queue.append({
                'url': url,
                'info': self.current_info,
                'format': self.format_var.get(),
                'quality': self.quality_var.get()
            })
            self.log_progress(f"Añadido a la cola: {self.current_info.get('title', url)}")

    def clear_download_info(self):
        self.url_entry.delete(0, tk.END)
        self.update_info_display("")
        if hasattr(self, 'current_info'):
            delattr(self, 'current_info')

    def browse_download_path(self):
        path = filedialog.askdirectory(initialdir=self.config.get("download_path", ""))
        if path:
            self.path_var.set(path)

    def test_spotify_connection(self):
        try:
            if not self.spotify_id_var.get() or not self.spotify_secret_var.get():
                messagebox.showwarning("Advertencia", "Ingrese las credenciales de Spotify")
                return

            spotify = spotipy.Spotify(client_credentials_manager=SpotifyClientCredentials(
                client_id=self.spotify_id_var.get(),
                client_secret=self.spotify_secret_var.get()
            ))

            # Prueba simple
            results = spotify.search(q='test', type='track', limit=1)
            messagebox.showinfo("Éxito", "Conexión con Spotify API exitosa")

        except Exception as e:
            messagebox.showerror("Error", f"Error de conexión con Spotify: {str(e)}")

    def save_configuration(self):
        self.config["download_path"] = self.path_var.get()
        self.config["spotify_client_id"] = self.spotify_id_var.get()
        self.config["spotify_client_secret"] = self.spotify_secret_var.get()
        self.config["concurrent_downloads"] = self.concurrent_var.get()
        self.config["audio_format"] = self.format_var.get()
        self.config["audio_quality"] = self.quality_var.get()
        self.config["create_playlists"] = self.playlist_var.get()
        self.config["auto_convert"] = self.convert_var.get()

        self.save_config()
        messagebox.showinfo("Éxito", "Configuración guardada correctamente")

    def reset_configuration(self):
        if messagebox.askyesno("Confirmar", "¿Restablecer configuración a valores por defecto?"):
            self.config = self.load_config()
            self.refresh_config_ui()

    def refresh_config_ui(self):
        self.path_var.set(self.config.get("download_path", ""))
        self.spotify_id_var.set(self.config.get("spotify_client_id", ""))
        self.spotify_secret_var.set(self.config.get("spotify_client_secret", ""))
        self.concurrent_var.set(self.config.get("concurrent_downloads", 3))

    def load_history(self):
        try:
            if os.path.exists("download_history.json"):
                with open("download_history.json", 'r', encoding='utf-8') as f:
                    self.download_history = json.load(f)
            self.refresh_history()
        except Exception as e:
            print(f"Error cargando historial: {e}")

    def save_history(self):
        try:
            with open("download_history.json", 'w', encoding='utf-8') as f:
                json.dump(self.download_history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando historial: {e}")

    def add_to_history(self, url, platform, status, title="", file_path=""):
        entry = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "url": url,
            "platform": platform,
            "title": title,
            "status": status,
            "file_path": file_path
        }
        self.download_history.append(entry)
        self.save_history()
        self.refresh_history()

    def refresh_history(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        for entry in reversed(self.download_history[-50:]):  # Últimos 50
            self.history_tree.insert("", 0, values=(
                entry.get("timestamp", ""),
                entry.get("platform", ""),
                entry.get("title", "")[:50],
                entry.get("status", ""),
                entry.get("file_path", "")
            ))

    def open_file_location(self):
        selection = self.history_tree.selection()
        if selection:
            item = self.history_tree.item(selection[0])
            file_path = item['values'][4]
            if file_path and os.path.exists(file_path):
                os.startfile(os.path.dirname(file_path))

    def clear_history(self):
        if messagebox.askyesno("Confirmar", "¿Limpiar todo el historial?"):
            self.download_history.clear()
            self.save_history()
            self.refresh_history()

    def export_history(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("CSV files", "*.csv")]
        )
        if filename:
            try:
                if filename.endswith('.csv'):
                    import csv
                    with open(filename, 'w', newline='', encoding='utf-8') as f:
                        writer = csv.DictWriter(f, fieldnames=['timestamp', 'platform', 'title', 'status', 'url', 'file_path'])
                        writer.writeheader()
                        writer.writerows(self.download_history)
                else:
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(self.download_history, f, indent=2, ensure_ascii=False)
                messagebox.showinfo("Éxito", "Historial exportado correctamente")
            except Exception as e:
                messagebox.showerror("Error", f"Error exportando historial: {str(e)}")

    def browse_convert_file(self):
        filename = filedialog.askopenfilename(
            filetypes=[
                ("Audio files", "*.mp3 *.wav *.flac *.aac *.ogg *.m4a"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.convert_file_var.set(filename)

    def convert_file(self):
        file_path = self.convert_file_var.get()
        if not file_path or not os.path.exists(file_path):
            messagebox.showwarning("Advertencia", "Seleccione un archivo válido")
            return

        convert_thread = threading.Thread(target=self.perform_conversion, args=(file_path,))
        convert_thread.daemon = True
        convert_thread.start()

    def perform_conversion(self, file_path):
        try:
            output_format = self.convert_format_var.get()
            quality = self.convert_quality_var.get()

            base_name = os.path.splitext(os.path.basename(file_path))[0]
            output_dir = os.path.dirname(file_path)
            output_path = os.path.join(output_dir, f"{base_name}_converted.{output_format}")

            self.log_convert_progress(f"Iniciando conversión: {os.path.basename(file_path)}")

            audio = AudioSegment.from_file(file_path)

            # Configurar parámetros de exportación
            export_params = {"format": output_format}

            if output_format == "mp3":
                export_params["bitrate"] = quality
            elif output_format == "wav":
                export_params["parameters"] = ["-ar", "44100"]

            audio.export(output_path, **export_params)

            self.log_convert_progress(f"Conversión completada: {os.path.basename(output_path)}")
            messagebox.showinfo("Éxito", f"Archivo convertido: {output_path}")

        except Exception as e:
            self.log_convert_progress(f"Error en conversión: {str(e)}")
            messagebox.showerror("Error", f"Error durante la conversión: {str(e)}")

    def log_convert_progress(self, message):
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"

        self.convert_progress_text.insert(tk.END, log_message)
        self.convert_progress_text.see(tk.END)
        self.master.update_idletasks()

    def batch_convert(self):
        files = filedialog.askopenfilenames(
            filetypes=[
                ("Audio files", "*.mp3 *.wav *.flac *.aac *.ogg *.m4a"),
                ("All files", "*.*")
            ]
        )
        if files:
            batch_thread = threading.Thread(target=self.perform_batch_conversion, args=(files,))
            batch_thread.daemon = True
            batch_thread.start()

    def perform_batch_conversion(self, files):
        for i, file_path in enumerate(files):
            try:
                self.log_convert_progress(f"Procesando {i+1}/{len(files)}: {os.path.basename(file_path)}")
                self.perform_conversion(file_path)
            except Exception as e:
                self.log_convert_progress(f"Error en {os.path.basename(file_path)}: {str(e)}")

        self.log_convert_progress("Conversión por lotes completada")
        messagebox.showinfo("Completado", "Conversión por lotes terminada")


def main():
    try:
        root = tk.Tk()
        app = DownloadSystem(root)
        root.mainloop()
    except Exception as e:
        print(f"Error iniciando aplicación: {e}")


if __name__ == "__main__":
    main()