#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REPRODUCTOR DEFINITIVO 003 - OPTIMIZADO SIN DEPENDENCIAS
========================================================
✅ Funciona SOLO con archivos WAV (sin ffmpeg)
✅ Segmentación FÍSICA real del audio
✅ Progresión REAL entre segmentos diferentes
✅ Repeticiones EXACTAS de cada segmento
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

# Configurar encoding para Windows
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class ReproductorDefinitivo003:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎵 Reproductor Definitivo 003 - SIN DEPENDENCIAS")
        self.root.geometry("480x650")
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

        # Audio
        self.volumen = 0.8
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=1024)
        pygame.mixer.init()
        pygame.mixer.music.set_volume(self.volumen)

        self.crear_interfaz()

    def crear_interfaz(self):
        """Crea la interfaz optimizada"""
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
            text="🎵 REPRODUCTOR DEFINITIVO 003",
            font=('Arial', 18, 'bold'),
            fg='#00ff88',
            bg='#0d1117'
        )
        titulo.pack(pady=(0, 10))

        subtitulo = tk.Label(
            content,
            text="🚀 SIN DEPENDENCIAS | 🎯 SOLO WAV | ⚡ PROGRESIÓN REAL",
            font=('Arial', 10),
            fg='#ffa500',
            bg='#0d1117'
        )
        subtitulo.pack(pady=(0, 20))

        # EXPLICACIÓN DEL FUNCIONAMIENTO
        explicacion_frame = tk.LabelFrame(
            content,
            text="📖 SEGMENTACIÓN NATIVA SIN DEPENDENCIAS",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 11, 'bold')
        )
        explicacion_frame.pack(fill=tk.X, pady=(0, 20))

        explicacion_text = """🚀 SEGMENTACIÓN NATIVA:

1️⃣ Lee archivos WAV directamente con Python nativo
2️⃣ Segmenta los datos de audio sin librerías externas
3️⃣ Crea archivos WAV temporales REALES para cada segmento
4️⃣ Reproduce cada segmento como archivo INDEPENDIENTE
5️⃣ AVANZA al siguiente segmento físico REAL

⚠️ IMPORTANTE: Solo funciona con archivos WAV
   (No requiere ffmpeg ni dependencias externas)

🎯 EJEMPLO: Audio WAV de 30s, Intervalo=10s, Repeticiones=2
   • Segmento 1: 0-10s → Repite 2 veces → CONTINÚA
   • Segmento 2: 10-20s → Repite 2 veces → CONTINÚA
   • Segmento 3: 20-30s → Repite 2 veces → TERMINA"""

        tk.Label(
            explicacion_frame,
            text=explicacion_text,
            font=('Arial', 9),
            fg='#ffffff',
            bg='#1a1a1a',
            justify=tk.LEFT
        ).pack(padx=15, pady=15)

        # ARCHIVO
        archivo_frame = tk.LabelFrame(
            content,
            text="📁 ARCHIVO DE AUDIO WAV",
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
        intervalo_container.pack(pady=10)

        tk.Label(
            intervalo_container,
            text="⏱️ Cada cuántos segundos repetir:",
            fg='#ffffff',
            bg='#1a1a1a',
            font=('Arial', 10, 'bold')
        ).pack(side=tk.LEFT)

        self.var_intervalo = tk.StringVar(value="5")
        tk.Entry(
            intervalo_container,
            textvariable=self.var_intervalo,
            width=8,
            justify=tk.CENTER,
            font=('Arial', 10),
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
        veces_container.pack(pady=10)

        tk.Label(
            veces_container,
            text="🔄 Cuántas veces repetir:",
            fg='#ffffff',
            bg='#1a1a1a',
            font=('Arial', 10, 'bold')
        ).pack(side=tk.LEFT)

        self.var_veces = tk.StringVar(value="2")
        tk.Entry(
            veces_container,
            textvariable=self.var_veces,
            width=8,
            justify=tk.CENTER,
            font=('Arial', 10),
            bg='#333333',
            fg='#ffffff'
        ).pack(side=tk.LEFT, padx=(10, 5))

        tk.Label(
            veces_container,
            text="veces cada segmento",
            fg='#ffffff',
            bg='#1a1a1a'
        ).pack(side=tk.LEFT)

        # Aplicar
        tk.Button(
            config_frame,
            text="✅ APLICAR CONFIGURACIÓN",
            command=self.aplicar_configuracion,
            bg='#ff6600',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=8
        ).pack(pady=15)

        # Estado actual
        self.label_config = tk.Label(
            config_frame,
            text="📋 Configuración: Cada 5 segundos, repetir 2 veces",
            font=('Arial', 10),
            fg='#ffa500',
            bg='#1a1a1a'
        )
        self.label_config.pack(pady=(0, 10))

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
        botones.pack(pady=15)

        self.btn_reproducir = tk.Button(
            botones,
            text="▶️ REPRODUCIR",
            command=self.toggle_reproduccion,
            bg='#00aa00',
            fg='white',
            font=('Arial', 12, 'bold'),
            padx=20,
            pady=12,
            state=tk.DISABLED
        )
        self.btn_reproducir.pack(side=tk.LEFT, padx=10)

        self.btn_detener = tk.Button(
            botones,
            text="⏹️ DETENER",
            command=self.detener,
            bg='#cc0000',
            fg='white',
            font=('Arial', 12, 'bold'),
            padx=20,
            pady=12,
            state=tk.DISABLED
        )
        self.btn_detener.pack(side=tk.LEFT, padx=10)

        # ESTADO EN TIEMPO REAL
        estado_frame = tk.LabelFrame(
            content,
            text="📊 ESTADO EN TIEMPO REAL",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 11, 'bold')
        )
        estado_frame.pack(fill=tk.X)

        self.label_estado = tk.Label(
            estado_frame,
            text="🎵 Estado: Esperando archivo WAV...",
            font=('Arial', 11, 'bold'),
            fg='#ffffff',
            bg='#1a1a1a'
        )
        self.label_estado.pack(pady=10)

        self.label_progreso = tk.Label(
            estado_frame,
            text="📊 Progreso: Segmento 0/0 | Repetición 0/0 | Tiempo total: 00:00",
            font=('Arial', 10),
            fg='#ffa500',
            bg='#1a1a1a'
        )
        self.label_progreso.pack(pady=(0, 10))

        # Configurar scroll
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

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
            self.label_estado.config(text="⏳ Cargando y analizando archivo WAV...")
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

            self.label_archivo.config(text=f"📁 {nombre} ({self.total_segmentos} segmentos)")
            self.btn_reproducir.config(state=tk.NORMAL)
            self.btn_detener.config(state=tk.NORMAL)

            self.label_estado.config(text="✅ Archivo WAV segmentado. ¡Listo para reproducir!")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el archivo WAV:\n{str(e)}")

    def crear_segmentacion_wav(self):
        """Crea archivos WAV físicos reales para cada segmento"""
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

            for i in range(self.total_segmentos):
                inicio_byte = i * bytes_por_segmento
                fin_byte = min((i + 1) * bytes_por_segmento, total_bytes)

                # Extraer datos del segmento
                datos_segmento = self.datos_audio[inicio_byte:fin_byte]

                # Crear archivo WAV temporal
                archivo_segmento = os.path.join(self.directorio_temp, f"segmento_{i+1}.wav")

                with wave.open(archivo_segmento, 'wb') as wav_segmento:
                    wav_segmento.setnchannels(self.channels)
                    wav_segmento.setsampwidth(self.sample_width)
                    wav_segmento.setframerate(self.sample_rate)
                    wav_segmento.writeframes(datos_segmento)

                self.segmentos_archivos.append(archivo_segmento)

                # Actualizar progreso
                self.label_estado.config(text=f"🔧 Creando segmento WAV {i+1}/{self.total_segmentos}...")
                self.root.update()

            print(f"✅ {self.total_segmentos} segmentos WAV físicos creados")

        except Exception as e:
            raise Exception(f"Error en segmentación WAV: {str(e)}")

    def limpiar_segmentos_temporales(self):
        """Limpia archivos temporales anteriores"""
        for archivo in self.segmentos_archivos:
            try:
                if os.path.exists(archivo):
                    os.remove(archivo)
            except:
                pass
        self.segmentos_archivos = []

    def aplicar_configuracion(self):
        """Aplica la configuración"""
        try:
            nuevo_intervalo = int(self.var_intervalo.get())
            nueva_repeticion = int(self.var_veces.get())

            if nuevo_intervalo <= 0 or nueva_repeticion <= 0:
                raise ValueError("Los valores deben ser mayores a 0")

            # Si cambió el intervalo, re-segmentar
            if nuevo_intervalo != self.intervalo_segundos and self.datos_audio:
                self.intervalo_segundos = nuevo_intervalo
                self.veces_repeticion = nueva_repeticion

                self.label_estado.config(text="⏳ Re-segmentando WAV con nuevo intervalo...")
                self.root.update()

                self.limpiar_segmentos_temporales()
                self.crear_segmentacion_wav()

                nombre = os.path.basename(self.archivo_actual)
                self.label_archivo.config(text=f"📁 {nombre} ({self.total_segmentos} segmentos)")
            else:
                self.intervalo_segundos = nuevo_intervalo
                self.veces_repeticion = nueva_repeticion

            self.label_config.config(
                text=f"📋 CONFIGURADO: Cada {self.intervalo_segundos} segundos, repetir {self.veces_repeticion} veces"
            )

            messagebox.showinfo(
                "Configuración Aplicada",
                f"✅ ¡PERFECTO!\n\n"
                f"⏱️ Intervalo: {self.intervalo_segundos} segundos\n"
                f"🔄 Repeticiones: {self.veces_repeticion} veces\n"
                f"📁 Segmentos WAV: {self.total_segmentos if hasattr(self, 'total_segmentos') else 0}\n\n"
                f"Cada segmento WAV se repetirá exactamente {self.veces_repeticion} veces,\n"
                f"luego continuará con el siguiente segmento REAL."
            )

        except ValueError:
            messagebox.showerror("Error", "Los valores deben ser números enteros positivos")

    def toggle_reproduccion(self):
        """Inicia o pausa la reproducción"""
        if not self.archivo_actual or not self.segmentos_archivos:
            messagebox.showwarning("Advertencia", "Primero selecciona un archivo WAV")
            return

        if not self.reproduciendo:
            self.iniciar_reproduccion()
        else:
            self.pausar_reproduccion()

    def iniciar_reproduccion(self):
        """Inicia la reproducción con segmentación física"""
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
        self.label_estado.config(text="🎵 INICIANDO REPRODUCCIÓN CON SEGMENTACIÓN WAV...")

        # Hilo de control con segmentación física
        self.hilo_control = threading.Thread(target=self.control_reproduccion_wav, daemon=True)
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
        self.label_estado.config(text="⏹️ DETENIDO")

    def control_reproduccion_wav(self):
        """Control principal con reproducción de segmentos WAV físicos reales"""
        while self.reproduciendo and not self.detener_hilo:
            if self.segmento_actual >= self.total_segmentos:
                # Terminó todo el audio
                self.root.after(0, self.reproduccion_completada)
                break

            # Cargar y reproducir segmento actual
            archivo_segmento = self.segmentos_archivos[self.segmento_actual]

            try:
                pygame.mixer.music.load(archivo_segmento)

                for repeticion in range(self.veces_repeticion):
                    if not self.reproduciendo or self.detener_hilo:
                        break

                    self.repeticiones_completadas = repeticion + 1

                    # Actualizar estado
                    self.root.after(0, lambda: self.label_estado.config(
                        text=f"🔄 Segmento WAV {self.segmento_actual + 1}/{self.total_segmentos} - Repetición {self.repeticiones_completadas}/{self.veces_repeticion}"
                    ))

                    # Reproducir segmento
                    pygame.mixer.music.play()

                    # Esperar a que termine el segmento
                    while pygame.mixer.music.get_busy() and self.reproduciendo and not self.detener_hilo:
                        if not self.pausado:
                            self.tiempo_total_transcurrido += 0.1
                            self.actualizar_progreso()
                        time.sleep(0.1)

                    # Pausa entre repeticiones
                    if repeticion < self.veces_repeticion - 1:
                        time.sleep(0.2)

                # Avanzar al siguiente segmento
                self.segmento_actual += 1

            except Exception as e:
                print(f"Error reproduciendo segmento WAV {self.segmento_actual + 1}: {e}")
                break

    def actualizar_progreso(self):
        """Actualiza el progreso en tiempo real"""
        minutos = int(self.tiempo_total_transcurrido // 60)
        segundos = int(self.tiempo_total_transcurrido % 60)

        self.root.after(0, lambda: self.label_progreso.config(
            text=f"📊 Segmento: {self.segmento_actual + 1}/{self.total_segmentos} | Repetición: {self.repeticiones_completadas}/{self.veces_repeticion} | Tiempo total: {minutos:02d}:{segundos:02d}"
        ))

    def reproduccion_completada(self):
        """Se ejecuta cuando termina toda la reproducción"""
        self.reproduciendo = False
        self.btn_reproducir.config(text="▶️ REPRODUCIR")
        self.label_estado.config(text="✅ REPRODUCCIÓN COMPLETADA - Todos los segmentos WAV procesados")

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
            os.rmdir(self.directorio_temp)
        except:
            pass

        pygame.mixer.quit()
        self.root.destroy()

if __name__ == "__main__":
    print("🎵 Iniciando Reproductor Definitivo 003...")
    print("🚀 Sin dependencias externas")
    print("📁 Solo archivos WAV")
    print("🔧 Segmentación WAV nativa con Python")
    print("🎯 Progresión REAL entre segmentos diferentes")
    try:
        app = ReproductorDefinitivo003()
        app.run()
    except Exception as e:
        print(f"❌ Error: {e}")
        input("Presiona Enter para continuar...")