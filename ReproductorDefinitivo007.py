#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REPRODUCTOR DEFINITIVO 007 - CON YOUTUBE Y FFMPEG INTEGRADO
==========================================================
✅ Funciona SOLO con archivos WAV (sin ffmpeg en PATH)
✅ Segmentación FÍSICA real del audio
✅ Progresión REAL entre segmentos diferentes
✅ Repeticiones EXACTAS de cada segmento
✅ CONTROL DE VELOCIDAD DE AUDIO
✅ DESCARGA DE AUDIO DESDE YOUTUBE con ffmpeg integrado
✅ Sin dependencias externas problemáticas
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pygame
import threading
import time
import tempfile
import wave
import struct
import subprocess
import urllib.request
import urllib.parse

# Configurar encoding para Windows
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class ReproductorDefinitivo007:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎵 Reproductor Definitivo 007 - YOUTUBE INTEGRADO")
        self.root.geometry("480x850")
        self.root.configure(bg='#0d1117')

        # Variables principales
        self.archivo_actual = None
        self.datos_audio = None
        self.reproduciendo = False
        self.pausado = False

        # Control de segmentos - FÍSICOS REALES
        self.intervalo_segundos = 5
        self.veces_repeticion = 2
        self.segmento_actual = 0
        self.repeticion_actual = 0
        self.tiempo_total_transcurrido = 0
        self.total_segmentos = 0

        # Control de velocidad
        self.velocidad_reproduccion = 1.0  # Velocidad normal
        self.velocidad_repeticion = 0.75   # Velocidad para repeticiones

        # Propiedades del audio WAV
        self.sample_rate = 44100
        self.channels = 2
        self.sample_width = 2

        # Estados del reproductor
        self.en_reproduccion_normal = True
        self.repeticiones_completadas = 0

        # Control de hilos
        self.hilo_control = None
        self.detener_hilo = False

        # Archivos temporales para segmentos
        self.directorio_temp = tempfile.mkdtemp()
        self.segmentos_archivos = []
        self.segmentos_velocidad = []  # Archivos con velocidad ajustada

        # Control de descarga
        self.descargando = False

        # Ruta de ffmpeg
        self.ffmpeg_path = r"C:\ffmpeg\bin\ffmpeg.exe"

        # Audio
        self.volumen = 0.8
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=1024)
        pygame.mixer.init()
        pygame.mixer.music.set_volume(self.volumen)

        self.crear_interfaz()

    def crear_interfaz(self):
        """Crea la interfaz optimizada con YouTube"""
        # Frame principal con scroll
        main_frame = tk.Frame(self.root, bg='#0d1117')
        main_frame.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(main_frame, bg='#0d1117')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#0d1117')

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Contenido
        content = tk.Frame(scrollable_frame, bg='#0d1117')
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # TÍTULO
        titulo = tk.Label(
            content,
            text="🎵 REPRODUCTOR + YOUTUBE",
            font=('Arial', 18, 'bold'),
            fg='#00ff88',
            bg='#0d1117'
        )
        titulo.pack(pady=(0, 10))

        subtitulo = tk.Label(
            content,
            text="📺 YouTube integrado | 🚀 Control velocidad | ⚡ WAV optimizado",
            font=('Arial', 10),
            fg='#ffa500',
            bg='#0d1117'
        )
        subtitulo.pack(pady=(0, 20))

        # YOUTUBE
        youtube_frame = tk.LabelFrame(
            content,
            text="📺 DESCARGA DESDE YOUTUBE",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 11, 'bold')
        )
        youtube_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Label(
            youtube_frame,
            text="📋 Pega la URL de YouTube:",
            fg='#ffffff',
            bg='#1a1a1a',
            font=('Arial', 10, 'bold')
        ).pack(pady=(10, 5))

        self.entry_youtube = tk.Entry(
            youtube_frame,
            font=('Arial', 10),
            bg='#333333',
            fg='#ffffff',
            width=50
        )
        self.entry_youtube.pack(pady=(0, 10), padx=10)

        botones_youtube = tk.Frame(youtube_frame, bg='#1a1a1a')
        botones_youtube.pack(pady=(0, 10))

        self.btn_descargar = tk.Button(
            botones_youtube,
            text="📥 DESCARGAR AUDIO",
            command=self.descargar_youtube,
            bg='#ff0000',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=8
        )
        self.btn_descargar.pack(side=tk.LEFT, padx=5)

        self.btn_ejemplo = tk.Button(
            botones_youtube,
            text="💡 EJEMPLO",
            command=self.mostrar_ejemplo,
            bg='#666666',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=8
        )
        self.btn_ejemplo.pack(side=tk.LEFT, padx=5)

        # Estado descarga
        self.label_descarga = tk.Label(
            youtube_frame,
            text="💡 Introduce URL de YouTube y descarga el audio",
            font=('Arial', 9),
            fg='#ffa500',
            bg='#1a1a1a'
        )
        self.label_descarga.pack(pady=(0, 10))

        # ARCHIVO LOCAL
        archivo_frame = tk.LabelFrame(
            content,
            text="📁 O SELECCIONA ARCHIVO WAV LOCAL",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 11, 'bold')
        )
        archivo_frame.pack(fill=tk.X, pady=(0, 15))

        self.label_archivo = tk.Label(
            archivo_frame,
            text="Ningún archivo seleccionado",
            font=('Arial', 10),
            fg='#ffffff',
            bg='#1a1a1a'
        )
        self.label_archivo.pack(pady=10)

        tk.Button(
            archivo_frame,
            text="📁 SELECCIONAR ARCHIVO WAV",
            command=self.seleccionar_archivo,
            bg='#0066cc',
            fg='white',
            font=('Arial', 11, 'bold'),
            padx=20,
            pady=8
        ).pack(pady=(0, 10))

        # CONFIGURACIÓN
        config_frame = tk.LabelFrame(
            content,
            text="⚙️ CONFIGURACIÓN DE REPETICIÓN",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 11, 'bold')
        )
        config_frame.pack(fill=tk.X, pady=(0, 15))

        # Intervalo
        intervalo_container = tk.Frame(config_frame, bg='#1a1a1a')
        intervalo_container.pack(pady=8)

        tk.Label(
            intervalo_container,
            text="⏱️ Cada cuántos segundos:",
            fg='#ffffff',
            bg='#1a1a1a',
            font=('Arial', 9, 'bold')
        ).pack(side=tk.LEFT)

        self.var_intervalo = tk.StringVar(value="5")
        tk.Entry(
            intervalo_container,
            textvariable=self.var_intervalo,
            width=6,
            justify=tk.CENTER,
            font=('Arial', 9),
            bg='#333333',
            fg='#ffffff'
        ).pack(side=tk.LEFT, padx=(10, 5))

        tk.Label(
            intervalo_container,
            text="segundos",
            fg='#ffffff',
            bg='#1a1a1a'
        ).pack(side=tk.LEFT)

        # Repeticiones
        veces_container = tk.Frame(config_frame, bg='#1a1a1a')
        veces_container.pack(pady=8)

        tk.Label(
            veces_container,
            text="🔄 Cuántas veces repetir:",
            fg='#ffffff',
            bg='#1a1a1a',
            font=('Arial', 9, 'bold')
        ).pack(side=tk.LEFT)

        self.var_veces = tk.StringVar(value="2")
        tk.Entry(
            veces_container,
            textvariable=self.var_veces,
            width=6,
            justify=tk.CENTER,
            font=('Arial', 9),
            bg='#333333',
            fg='#ffffff'
        ).pack(side=tk.LEFT, padx=(10, 5))

        tk.Label(
            veces_container,
            text="veces",
            fg='#ffffff',
            bg='#1a1a1a'
        ).pack(side=tk.LEFT)

        # Aplicar
        tk.Button(
            config_frame,
            text="✅ APLICAR",
            command=self.aplicar_configuracion,
            bg='#ff6600',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=8
        ).pack(pady=8)

        # Estado actual
        self.label_config = tk.Label(
            config_frame,
            text="Cada 5 segundos, repetir 2 veces",
            font=('Arial', 9),
            fg='#ffa500',
            bg='#1a1a1a'
        )
        self.label_config.pack(pady=(0, 8))

        # CONTROL DE VELOCIDAD
        velocidad_frame = tk.LabelFrame(
            content,
            text="🚀 CONTROL DE VELOCIDAD",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 11, 'bold')
        )
        velocidad_frame.pack(fill=tk.X, pady=(0, 15))

        # Velocidad normal
        vel_normal_container = tk.Frame(velocidad_frame, bg='#1a1a1a')
        vel_normal_container.pack(pady=8)

        tk.Label(
            vel_normal_container,
            text="🎵 Velocidad normal:",
            fg='#ffffff',
            bg='#1a1a1a',
            font=('Arial', 9, 'bold')
        ).pack(side=tk.LEFT)

        self.var_vel_normal = tk.StringVar(value="1.0")
        tk.Entry(
            vel_normal_container,
            textvariable=self.var_vel_normal,
            width=6,
            justify=tk.CENTER,
            font=('Arial', 9),
            bg='#333333',
            fg='#ffffff'
        ).pack(side=tk.LEFT, padx=(5, 5))

        # Velocidad repeticiones
        vel_rep_container = tk.Frame(velocidad_frame, bg='#1a1a1a')
        vel_rep_container.pack(pady=8)

        tk.Label(
            vel_rep_container,
            text="🔄 Velocidad repeticiones:",
            fg='#ffffff',
            bg='#1a1a1a',
            font=('Arial', 9, 'bold')
        ).pack(side=tk.LEFT)

        self.var_vel_repeticion = tk.StringVar(value="0.75")
        tk.Entry(
            vel_rep_container,
            textvariable=self.var_vel_repeticion,
            width=6,
            justify=tk.CENTER,
            font=('Arial', 9),
            bg='#333333',
            fg='#ffffff'
        ).pack(side=tk.LEFT, padx=(5, 5))

        # Estado velocidad
        self.label_velocidad = tk.Label(
            velocidad_frame,
            text="Normal: 1.0x | Repeticiones: 0.75x",
            font=('Arial', 9),
            fg='#ffa500',
            bg='#1a1a1a'
        )
        self.label_velocidad.pack(pady=(0, 8))

        # CONTROLES
        controles_frame = tk.LabelFrame(
            content,
            text="🎮 CONTROLES",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 11, 'bold')
        )
        controles_frame.pack(fill=tk.X, pady=(0, 15))

        botones = tk.Frame(controles_frame, bg='#1a1a1a')
        botones.pack(pady=10)

        self.btn_reproducir = tk.Button(
            botones,
            text="▶️ REPRODUCIR",
            command=self.toggle_reproduccion,
            bg='#00aa00',
            fg='white',
            font=('Arial', 11, 'bold'),
            padx=15,
            pady=8,
            state=tk.DISABLED
        )
        self.btn_reproducir.pack(side=tk.LEFT, padx=5)

        self.btn_detener = tk.Button(
            botones,
            text="⏹️ DETENER",
            command=self.detener,
            bg='#cc0000',
            fg='white',
            font=('Arial', 11, 'bold'),
            padx=15,
            pady=8,
            state=tk.DISABLED
        )
        self.btn_detener.pack(side=tk.LEFT, padx=5)

        # ESTADO
        estado_frame = tk.LabelFrame(
            content,
            text="📊 ESTADO",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 11, 'bold')
        )
        estado_frame.pack(fill=tk.X)

        self.label_estado = tk.Label(
            estado_frame,
            text="Esperando archivo o YouTube...",
            font=('Arial', 10, 'bold'),
            fg='#ffffff',
            bg='#1a1a1a'
        )
        self.label_estado.pack(pady=8)

        self.label_progreso = tk.Label(
            estado_frame,
            text="Segmento: 0/0 | Repetición: 0/0",
            font=('Arial', 9),
            fg='#ffa500',
            bg='#1a1a1a'
        )
        self.label_progreso.pack(pady=(0, 8))

        # Configurar scroll
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

    def mostrar_ejemplo(self):
        """Muestra ejemplo de URL de YouTube"""
        ejemplo = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        self.entry_youtube.delete(0, tk.END)
        self.entry_youtube.insert(0, ejemplo)

        messagebox.showinfo(
            "Ejemplo de URL",
            "📺 EJEMPLO DE URL DE YOUTUBE:\n\n"
            f"{ejemplo}\n\n"
            "💡 INSTRUCCIONES:\n"
            "1. Ve a YouTube\n"
            "2. Encuentra el video que quieres\n"
            "3. Copia la URL del navegador\n"
            "4. Pégala aquí y presiona 'DESCARGAR AUDIO'\n\n"
            "✅ FFMPEG INTEGRADO: No necesitas configurar nada más"
        )

    def verificar_dependencias(self):
        """Verifica que las dependencias estén disponibles"""
        errores = []

        # Verificar yt-dlp
        try:
            subprocess.run(["yt-dlp", "--version"], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            errores.append("yt-dlp no está instalado. Ejecuta: pip install yt-dlp")

        # Verificar ffmpeg
        if not os.path.exists(self.ffmpeg_path):
            errores.append(f"ffmpeg no encontrado en: {self.ffmpeg_path}")

        return errores

    def descargar_youtube(self):
        """Descarga audio desde YouTube"""
        url = self.entry_youtube.get().strip()

        if not url:
            messagebox.showwarning("URL vacía", "Por favor introduce una URL de YouTube")
            return

        if not ("youtube.com" in url or "youtu.be" in url):
            messagebox.showwarning("URL inválida", "Por favor introduce una URL válida de YouTube")
            return

        if self.descargando:
            messagebox.showinfo("Descarga en progreso", "Ya hay una descarga en curso")
            return

        # Verificar dependencias
        errores = self.verificar_dependencias()
        if errores:
            messagebox.showerror(
                "Dependencias faltantes",
                "❌ FALTAN DEPENDENCIAS:\n\n" + "\n".join(errores) +
                "\n\n💡 SOLUCIÓN:\n"
                "1. pip install yt-dlp\n"
                "2. Verificar que ffmpeg esté en C:\\ffmpeg\\bin\\ffmpeg.exe\n\n"
                "⚠️ ALTERNATIVA:\n"
                "Descarga el audio manualmente y conviértelo a WAV,\n"
                "luego usa 'SELECCIONAR ARCHIVO WAV'"
            )
            return

        # Iniciar descarga en hilo separado
        self.descargando = True
        self.btn_descargar.config(state=tk.DISABLED)
        self.label_descarga.config(text="📥 Descargando audio de YouTube...")

        hilo_descarga = threading.Thread(target=self.proceso_descarga_youtube, args=(url,), daemon=True)
        hilo_descarga.start()

    def proceso_descarga_youtube(self, url):
        """Proceso de descarga de YouTube con ffmpeg integrado"""
        try:
            # Archivo temporal para descarga
            archivo_temp = os.path.join(self.directorio_temp, "youtube_audio")

            # Comando yt-dlp con ffmpeg específico
            comando = [
                "yt-dlp",
                "-x",  # Solo audio
                "--audio-format", "wav",  # Formato WAV
                "--audio-quality", "0",   # Mejor calidad
                "--ffmpeg-location", self.ffmpeg_path,  # Ruta específica de ffmpeg
                "-o", archivo_temp + ".%(ext)s",       # Archivo salida
                url
            ]

            self.root.after(0, lambda: self.label_descarga.config(text="⏳ Descargando y convirtiendo a WAV..."))

            # Ejecutar descarga
            resultado = subprocess.run(comando, capture_output=True, text=True)

            if resultado.returncode == 0:
                # Buscar el archivo descargado
                archivo_descargado = None
                for archivo in os.listdir(self.directorio_temp):
                    if archivo.startswith("youtube_audio") and archivo.endswith(".wav"):
                        archivo_descargado = os.path.join(self.directorio_temp, archivo)
                        break

                if archivo_descargado and os.path.exists(archivo_descargado):
                    # Cargar el archivo descargado
                    self.root.after(0, lambda: self.cargar_archivo_descargado(archivo_descargado))
                else:
                    self.root.after(0, lambda: self.error_descarga("No se encontró el archivo descargado"))
            else:
                error_msg = resultado.stderr if resultado.stderr else "Error desconocido"
                self.root.after(0, lambda: self.error_descarga(f"Error en descarga: {error_msg}"))

        except Exception as e:
            self.root.after(0, lambda: self.error_descarga(f"Error en proceso: {str(e)}"))
        finally:
            self.descargando = False
            self.root.after(0, lambda: self.btn_descargar.config(state=tk.NORMAL))

    def cargar_archivo_descargado(self, archivo_descargado):
        """Carga el archivo descargado de YouTube"""
        try:
            self.cargar_archivo(archivo_descargado)
            self.label_descarga.config(text="✅ Audio descargado y cargado desde YouTube")
            messagebox.showinfo(
                "Descarga Completada",
                "🎉 ¡Éxito!\n\n"
                "✅ Audio descargado de YouTube\n"
                "✅ Convertido a WAV\n"
                "✅ Listo para reproducir con repeticiones\n\n"
                "Ahora puedes configurar intervalos y velocidades."
            )
        except Exception as e:
            self.error_descarga(f"Error cargando archivo: {str(e)}")

    def error_descarga(self, mensaje):
        """Maneja errores de descarga"""
        self.label_descarga.config(text="❌ Error en descarga")
        messagebox.showerror("Error de Descarga", f"❌ {mensaje}")

    def seleccionar_archivo(self):
        """Selecciona archivo de audio WAV"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo de audio WAV",
            filetypes=[
                ("Archivos WAV", "*.wav"),
                ("Todos", "*.*")
            ]
        )

        if archivo:
            if not archivo.lower().endswith('.wav'):
                messagebox.showwarning(
                    "Formato no compatible",
                    "Este reproductor solo funciona con archivos WAV.\n"
                    "Convierte tu archivo a WAV primero."
                )
                return
            self.cargar_archivo(archivo)

    def cargar_archivo(self, archivo):
        """Carga el archivo WAV y crea segmentación física"""
        try:
            self.label_estado.config(text="Cargando archivo...")
            self.root.update()

            # Leer archivo WAV con wave nativo de Python
            with wave.open(archivo, 'rb') as wav_file:
                # Obtener propiedades del audio
                self.channels = wav_file.getnchannels()
                self.sample_width = wav_file.getsampwidth()
                self.sample_rate = wav_file.getframerate()
                frames_total = wav_file.getnframes()

                # Leer todos los datos de audio
                self.datos_audio = wav_file.readframes(frames_total)

            self.archivo_actual = archivo
            nombre = os.path.basename(archivo)

            # Limpiar segmentos anteriores
            self.limpiar_segmentos_temporales()

            # Crear segmentación física
            self.crear_segmentacion_wav()

            self.label_archivo.config(text=f"📁 {nombre}")
            self.btn_reproducir.config(state=tk.NORMAL)
            self.btn_detener.config(state=tk.NORMAL)

            self.label_estado.config(text="Archivo cargado. ¡Listo!")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el archivo WAV:\n{str(e)}")

    def crear_segmentacion_wav(self):
        """Crea archivos WAV físicos reales para cada segmento con velocidades"""
        try:
            # Calcular frames por segundo
            frames_por_segundo = self.sample_rate * self.channels * self.sample_width
            bytes_por_segundo = frames_por_segundo

            # Calcular total de bytes y segmentos
            total_bytes = len(self.datos_audio)
            bytes_por_segmento = int(bytes_por_segundo * self.intervalo_segundos)

            self.total_segmentos = int(total_bytes // bytes_por_segmento)
            if total_bytes % bytes_por_segmento > 0:
                self.total_segmentos += 1

            self.segmentos_archivos = []
            self.segmentos_velocidad = []

            for i in range(self.total_segmentos):
                inicio_byte = i * bytes_por_segmento
                fin_byte = min((i + 1) * bytes_por_segmento, total_bytes)

                # Extraer datos del segmento
                datos_segmento = self.datos_audio[inicio_byte:fin_byte]

                # Crear archivo WAV temporal normal
                archivo_normal = os.path.join(self.directorio_temp, f"seg_normal_{i+1}.wav")
                with wave.open(archivo_normal, 'wb') as wav_normal:
                    wav_normal.setnchannels(self.channels)
                    wav_normal.setsampwidth(self.sample_width)
                    wav_normal.setframerate(int(self.sample_rate * self.velocidad_reproduccion))
                    wav_normal.writeframes(datos_segmento)

                # Crear archivo WAV temporal para repeticiones (velocidad lenta)
                archivo_lento = os.path.join(self.directorio_temp, f"seg_lento_{i+1}.wav")
                with wave.open(archivo_lento, 'wb') as wav_lento:
                    wav_lento.setnchannels(self.channels)
                    wav_lento.setsampwidth(self.sample_width)
                    wav_lento.setframerate(int(self.sample_rate * self.velocidad_repeticion))
                    wav_lento.writeframes(datos_segmento)

                self.segmentos_archivos.append(archivo_normal)
                self.segmentos_velocidad.append(archivo_lento)

                # Actualizar progreso
                self.label_estado.config(text=f"Creando segmento {i+1}/{self.total_segmentos}...")
                self.root.update()

            print(f"✅ {self.total_segmentos} segmentos creados")

        except Exception as e:
            raise Exception(f"Error en segmentación: {str(e)}")

    def limpiar_segmentos_temporales(self):
        """Limpia archivos temporales anteriores"""
        for archivo in self.segmentos_archivos:
            try:
                if os.path.exists(archivo):
                    os.remove(archivo)
            except:
                pass
        for archivo in self.segmentos_velocidad:
            try:
                if os.path.exists(archivo):
                    os.remove(archivo)
            except:
                pass
        self.segmentos_archivos = []
        self.segmentos_velocidad = []

    def aplicar_configuracion(self):
        """Aplica la configuración incluyendo velocidades"""
        try:
            nuevo_intervalo = int(self.var_intervalo.get())
            nueva_repeticion = int(self.var_veces.get())
            nueva_vel_normal = float(self.var_vel_normal.get())
            nueva_vel_repeticion = float(self.var_vel_repeticion.get())

            if nuevo_intervalo <= 0 or nueva_repeticion <= 0:
                raise ValueError("Los valores deben ser mayores a 0")
            if nueva_vel_normal <= 0 or nueva_vel_repeticion <= 0:
                raise ValueError("Las velocidades deben ser mayores a 0")

            # Actualizar valores
            self.intervalo_segundos = nuevo_intervalo
            self.veces_repeticion = nueva_repeticion
            self.velocidad_reproduccion = nueva_vel_normal
            self.velocidad_repeticion = nueva_vel_repeticion

            # Si hay archivo cargado, re-segmentar
            if self.datos_audio:
                self.label_estado.config(text="Re-configurando...")
                self.root.update()

                self.limpiar_segmentos_temporales()
                self.crear_segmentacion_wav()

                nombre = os.path.basename(self.archivo_actual)
                self.label_archivo.config(text=f"📁 {nombre}")

            self.label_config.config(
                text=f"Cada {self.intervalo_segundos}s, repetir {self.veces_repeticion} veces"
            )

            self.label_velocidad.config(
                text=f"Normal: {self.velocidad_reproduccion}x | Repeticiones: {self.velocidad_repeticion}x"
            )

            messagebox.showinfo(
                "Configuración Aplicada",
                f"✅ Configurado!\n\n"
                f"Intervalo: {self.intervalo_segundos}s\n"
                f"Repeticiones: {self.veces_repeticion} veces\n"
                f"Velocidad normal: {self.velocidad_reproduccion}x\n"
                f"Velocidad repeticiones: {self.velocidad_repeticion}x"
            )

        except ValueError as e:
            messagebox.showerror("Error", f"Error en valores: {str(e)}")

    def toggle_reproduccion(self):
        """Inicia o pausa la reproducción"""
        if not self.archivo_actual or not self.segmentos_archivos:
            messagebox.showwarning("Advertencia", "Primero selecciona un archivo o descarga de YouTube")
            return

        if not self.reproduciendo:
            self.iniciar_reproduccion()
        else:
            self.pausar_reproduccion()

    def iniciar_reproduccion(self):
        """Inicia la reproducción con segmentación física y velocidades"""
        self.reproduciendo = True
        self.pausado = False
        self.detener_hilo = False

        # Reiniciar contadores
        self.segmento_actual = 0
        self.repeticion_actual = 0
        self.tiempo_total_transcurrido = 0
        self.en_reproduccion_normal = True
        self.repeticiones_completadas = 0

        self.btn_reproducir.config(text="⏸️ PAUSAR")
        self.label_estado.config(text="Reproduciendo...")

        # Hilo de control con segmentación física
        self.hilo_control = threading.Thread(target=self.control_reproduccion_velocidad, daemon=True)
        self.hilo_control.start()

    def pausar_reproduccion(self):
        """Pausa/reanuda la reproducción"""
        if self.pausado:
            self.pausado = False
            pygame.mixer.music.unpause()
            self.btn_reproducir.config(text="⏸️ PAUSAR")
        else:
            self.pausado = True
            pygame.mixer.music.pause()
            self.btn_reproducir.config(text="▶️ CONTINUAR")

    def detener(self):
        """Detiene la reproducción"""
        self.reproduciendo = False
        self.pausado = False
        self.detener_hilo = True

        pygame.mixer.music.stop()

        self.btn_reproducir.config(text="▶️ REPRODUCIR")
        self.label_estado.config(text="Detenido")

    def control_reproduccion_velocidad(self):
        """Control principal con velocidades diferentes"""
        while self.reproduciendo and not self.detener_hilo:
            if self.segmento_actual >= self.total_segmentos:
                # Terminó todo el audio
                self.root.after(0, self.reproduccion_completada)
                break

            try:
                # Primera reproducción (velocidad normal)
                archivo_normal = self.segmentos_archivos[self.segmento_actual]
                pygame.mixer.music.load(archivo_normal)

                self.root.after(0, lambda: self.label_estado.config(
                    text=f"Segmento {self.segmento_actual + 1} - Primera reproducción"
                ))

                pygame.mixer.music.play()

                # Esperar a que termine
                while pygame.mixer.music.get_busy() and self.reproduciendo and not self.detener_hilo:
                    if not self.pausado:
                        self.tiempo_total_transcurrido += 0.1
                        self.actualizar_progreso("Normal")
                    time.sleep(0.1)

                # Repeticiones (velocidad lenta)
                archivo_lento = self.segmentos_velocidad[self.segmento_actual]

                for repeticion in range(self.veces_repeticion):
                    if not self.reproduciendo or self.detener_hilo:
                        break

                    self.repeticiones_completadas = repeticion + 1

                    # Actualizar estado
                    self.root.after(0, lambda: self.label_estado.config(
                        text=f"Segmento {self.segmento_actual + 1} - Repetición {self.repeticiones_completadas}"
                    ))

                    pygame.mixer.music.load(archivo_lento)
                    pygame.mixer.music.play()

                    # Esperar a que termine la repetición
                    while pygame.mixer.music.get_busy() and self.reproduciendo and not self.detener_hilo:
                        if not self.pausado:
                            self.tiempo_total_transcurrido += 0.1
                            self.actualizar_progreso("Repetición")
                        time.sleep(0.1)

                    # Pausa entre repeticiones
                    if repeticion < self.veces_repeticion - 1:
                        time.sleep(0.3)

                # Avanzar al siguiente segmento
                self.segmento_actual += 1
                self.repeticiones_completadas = 0

                # Pausa entre segmentos
                time.sleep(0.5)

            except Exception as e:
                print(f"Error reproduciendo segmento {self.segmento_actual + 1}: {e}")
                break

    def actualizar_progreso(self, tipo_reproduccion):
        """Actualiza el progreso en tiempo real"""
        velocidad_actual = self.velocidad_reproduccion if tipo_reproduccion == "Normal" else self.velocidad_repeticion

        self.root.after(0, lambda: self.label_progreso.config(
            text=f"Segmento: {self.segmento_actual + 1}/{self.total_segmentos} | Repetición: {self.repeticiones_completadas}/{self.veces_repeticion} | Velocidad: {velocidad_actual}x"
        ))

    def reproduccion_completada(self):
        """Se ejecuta cuando termina toda la reproducción"""
        self.reproduciendo = False
        self.btn_reproducir.config(text="▶️ REPRODUCIR")
        self.label_estado.config(text="✅ Reproducción completada")

    def run(self):
        """Ejecuta la aplicación"""
        self.root.protocol("WM_DELETE_WINDOW", self.al_cerrar)
        self.root.mainloop()

    def al_cerrar(self):
        """Cierra la aplicación"""
        self.detener()
        self.limpiar_segmentos_temporales()

        # Limpiar directorio temporal
        try:
            # Limpiar archivos de YouTube también
            for archivo in os.listdir(self.directorio_temp):
                if archivo.startswith("youtube_"):
                    try:
                        os.remove(os.path.join(self.directorio_temp, archivo))
                    except:
                        pass
            os.rmdir(self.directorio_temp)
        except:
            pass

        pygame.mixer.quit()
        self.root.destroy()

if __name__ == "__main__":
    print("🎵 Iniciando Reproductor Definitivo 007...")
    print("📺 Con descarga de YouTube y ffmpeg integrado")
    print("🚀 Con control de velocidad avanzado")
    print("📁 Solo archivos WAV")
    print("🔧 Segmentación WAV nativa con Python")
    print("🎯 Velocidades independientes para normal y repeticiones")
    try:
        app = ReproductorDefinitivo007()
        app.run()
    except Exception as e:
        print(f"❌ Error: {e}")
        input("Presiona Enter para continuar...")