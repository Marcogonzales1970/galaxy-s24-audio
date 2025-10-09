#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REPRODUCTOR MOBILE 010 - VERSIÓN MÓVIL COMPLETA
==============================================
✅ Basado en ReproductorDefinitivo010.py
✅ Interfaz adaptada para dispositivos móviles
✅ Botones grandes para tocar con dedos
✅ Navegación por pestañas
✅ Todas las funcionalidades del 010
✅ Control completo de estados y reinicio
✅ YouTube + archivos locales WAV
✅ Velocidades independientes
✅ Organización de archivos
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
from datetime import datetime
import re

# Configurar encoding para Windows
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class ReproductorMobile010:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("📱 Reproductor Mobile 010")
        self.root.geometry("400x700")  # Formato móvil vertical
        self.root.configure(bg='#000000')

        # INICIALIZAR COMPLETAMENTE TODOS LOS ESTADOS
        self.reiniciar_estados_completo()

        # Organización de archivos
        self.directorio_base = os.path.dirname(os.path.abspath(__file__))
        self.carpeta_youtube = os.path.join(self.directorio_base, "AudiosYouTube")
        self.carpeta_segmentos = os.path.join(self.directorio_base, "SegmentosTemp")

        # Crear carpetas si no existen
        self.crear_carpetas_organizacion()

        # Control de descarga
        self.descargando = False

        # Ruta de ffmpeg
        self.ffmpeg_path = r"C:\ffmpeg\bin\ffmpeg.exe"

        # Audio - REINICIALIZAR PYGAME
        self.inicializar_pygame()

        self.crear_interfaz_mobile()

    def reiniciar_estados_completo(self):
        """MÉTODO PRINCIPAL: Reinicia TODOS los estados a valores iniciales"""
        print("🔄 Reiniciando estados completo (Mobile)...")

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
        self.velocidad_repeticion = 1.50   # Velocidad para repeticiones

        # Propiedades del audio WAV
        self.sample_rate = 44100
        self.channels = 2
        self.sample_width = 2

        # Estados del reproductor
        self.en_reproduccion_normal = True
        self.repeticiones_completadas = 0

        # Variables de tiempo
        self.duracion_total_segundos = 0
        self.tiempo_transcurrido_segundos = 0
        self.tiempo_segmento_actual = 0

        # Control de hilos MEJORADO
        self.hilo_control = None
        self.detener_hilo = False
        self.configuracion_cambiada = False
        self.lock_configuracion = threading.Lock()

        # Archivos temporales para segmentos
        self.segmentos_archivos = []
        self.segmentos_velocidad = []

        # Audio
        self.volumen = 0.8

        print("✅ Estados reiniciados completamente (Mobile)")

    def inicializar_pygame(self):
        """Inicializa pygame con limpieza previa"""
        try:
            # Cerrar pygame si estaba inicializado
            pygame.mixer.quit()
        except:
            pass

        try:
            # Reinicializar pygame
            pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=1024)
            pygame.mixer.init()
            pygame.mixer.music.set_volume(self.volumen)
            print("🎵 Pygame reinicializado correctamente (Mobile)")
        except Exception as e:
            print(f"⚠️ Error reinicializando pygame: {e}")

    def crear_carpetas_organizacion(self):
        """Crea las carpetas de organización"""
        try:
            os.makedirs(self.carpeta_youtube, exist_ok=True)
            os.makedirs(self.carpeta_segmentos, exist_ok=True)
            print(f"📁 Carpetas creadas (Mobile):")
            print(f"   • YouTube: {self.carpeta_youtube}")
            print(f"   • Segmentos: {self.carpeta_segmentos}")
        except Exception as e:
            print(f"⚠️ Error creando carpetas: {e}")

    def crear_interfaz_mobile(self):
        """Crea la interfaz móvil con pestañas"""
        # Crear notebook para pestañas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Crear pestañas
        self.crear_pestaña_principal()
        self.crear_pestaña_configuracion()
        self.crear_pestaña_youtube()
        self.crear_pestaña_estado()

        # Estilo para pestañas grandes (mobile-friendly)
        style = ttk.Style()
        style.configure('TNotebook.Tab', padding=[20, 15])

    def crear_pestaña_principal(self):
        """Pestaña principal con controles básicos"""
        frame_principal = tk.Frame(self.notebook, bg='#000000')
        self.notebook.add(frame_principal, text="🎵 PRINCIPAL")

        # Scroll para contenido
        canvas = tk.Canvas(frame_principal, bg='#000000')
        scrollbar = ttk.Scrollbar(frame_principal, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#000000')

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Contenido principal
        content = tk.Frame(scrollable_frame, bg='#000000')
        content.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # TÍTULO MÓVIL
        titulo = tk.Label(
            content,
            text="📱 REPRODUCTOR\nMOBILE 010",
            font=('Arial', 18, 'bold'),
            fg='#00ff88',
            bg='#000000',
            justify=tk.CENTER
        )
        titulo.pack(pady=(0, 20))

        # ARCHIVO ACTUAL
        archivo_frame = tk.LabelFrame(
            content,
            text="📁 ARCHIVO",
            fg='#00ff88',
            bg='#111111',
            font=('Arial', 12, 'bold')
        )
        archivo_frame.pack(fill=tk.X, pady=(0, 15))

        self.label_archivo = tk.Label(
            archivo_frame,
            text="Ningún archivo seleccionado",
            font=('Arial', 10),
            fg='#ffffff',
            bg='#111111',
            wraplength=300
        )
        self.label_archivo.pack(pady=15)

        # Botones de archivos - GRANDES PARA MÓVIL
        botones_archivo = tk.Frame(archivo_frame, bg='#111111')
        botones_archivo.pack(pady=(0, 15))

        tk.Button(
            botones_archivo,
            text="📁 ARCHIVO\nLOCAL",
            command=self.seleccionar_archivo,
            bg='#0066cc',
            fg='white',
            font=('Arial', 12, 'bold'),
            width=8,
            height=3,
            padx=10,
            pady=10
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            botones_archivo,
            text="📺 DE\nYOUTUBE",
            command=self.seleccionar_archivo_youtube,
            bg='#ff0000',
            fg='white',
            font=('Arial', 12, 'bold'),
            width=8,
            height=3,
            padx=10,
            pady=10
        ).pack(side=tk.LEFT, padx=5)

        # CONTROLES PRINCIPALES - GRANDES PARA TOCAR
        controles_frame = tk.LabelFrame(
            content,
            text="🎮 CONTROLES",
            fg='#00ff88',
            bg='#111111',
            font=('Arial', 12, 'bold')
        )
        controles_frame.pack(fill=tk.X, pady=(0, 15))

        # Primera fila de controles
        fila1 = tk.Frame(controles_frame, bg='#111111')
        fila1.pack(pady=15)

        self.btn_reproducir = tk.Button(
            fila1,
            text="▶️\nREPRODUCIR",
            command=self.toggle_reproduccion,
            bg='#00aa00',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=10,
            height=4,
            state=tk.DISABLED
        )
        self.btn_reproducir.pack(side=tk.LEFT, padx=5)

        self.btn_pausar = tk.Button(
            fila1,
            text="⏸️\nPAUSAR",
            command=self.pausar_continuar,
            bg='#ff9800',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=10,
            height=4,
            state=tk.DISABLED
        )
        self.btn_pausar.pack(side=tk.LEFT, padx=5)

        # Segunda fila de controles
        fila2 = tk.Frame(controles_frame, bg='#111111')
        fila2.pack(pady=(0, 15))

        self.btn_detener = tk.Button(
            fila2,
            text="⏹️\nDETENER",
            command=self.detener_completo,
            bg='#cc0000',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=10,
            height=4,
            state=tk.DISABLED
        )
        self.btn_detener.pack(side=tk.LEFT, padx=5)

        self.btn_reiniciar = tk.Button(
            fila2,
            text="🔄\nREINICIAR",
            command=self.reiniciar_todo,
            bg='#9c27b0',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=10,
            height=4
        )
        self.btn_reiniciar.pack(side=tk.LEFT, padx=5)

        # PROGRESO VISUAL
        progreso_frame = tk.LabelFrame(
            content,
            text="📊 PROGRESO",
            fg='#00ff88',
            bg='#111111',
            font=('Arial', 12, 'bold')
        )
        progreso_frame.pack(fill=tk.X)

        self.label_estado = tk.Label(
            progreso_frame,
            text="Esperando archivo...",
            font=('Arial', 11, 'bold'),
            fg='#ffffff',
            bg='#111111',
            wraplength=300
        )
        self.label_estado.pack(pady=10)

        self.label_progreso = tk.Label(
            progreso_frame,
            text="Segmento: 0/0\nRepetición: 0/0",
            font=('Arial', 10),
            fg='#ffa500',
            bg='#111111',
            justify=tk.CENTER
        )
        self.label_progreso.pack(pady=(0, 10))

        # Configurar scroll
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

    def crear_pestaña_configuracion(self):
        """Pestaña de configuración"""
        frame_config = tk.Frame(self.notebook, bg='#000000')
        self.notebook.add(frame_config, text="⚙️ CONFIG")

        # Scroll para configuración
        canvas = tk.Canvas(frame_config, bg='#000000')
        scrollbar = ttk.Scrollbar(frame_config, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#000000')

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        content = tk.Frame(scrollable_frame, bg='#000000')
        content.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # CONFIGURACIÓN DE REPETICIÓN
        config_frame = tk.LabelFrame(
            content,
            text="⚙️ REPETICIÓN",
            fg='#00ff88',
            bg='#111111',
            font=('Arial', 12, 'bold')
        )
        config_frame.pack(fill=tk.X, pady=(0, 15))

        # Intervalo con controles táctiles
        tk.Label(
            config_frame,
            text="⏱️ Cada cuántos segundos:",
            fg='#ffffff',
            bg='#111111',
            font=('Arial', 11, 'bold')
        ).pack(pady=(15, 5))

        intervalo_frame = tk.Frame(config_frame, bg='#111111')
        intervalo_frame.pack(pady=(0, 15))

        tk.Button(
            intervalo_frame,
            text="➖",
            command=lambda: self.cambiar_intervalo(-1),
            bg='#cc0000',
            fg='white',
            font=('Arial', 16, 'bold'),
            width=3,
            height=2
        ).pack(side=tk.LEFT, padx=5)

        self.var_intervalo = tk.StringVar(value="5")
        self.entry_intervalo = tk.Entry(
            intervalo_frame,
            textvariable=self.var_intervalo,
            width=8,
            justify=tk.CENTER,
            font=('Arial', 16, 'bold'),
            bg='#333333',
            fg='#ffffff'
        )
        self.entry_intervalo.pack(side=tk.LEFT, padx=5)

        tk.Button(
            intervalo_frame,
            text="➕",
            command=lambda: self.cambiar_intervalo(1),
            bg='#00aa00',
            fg='white',
            font=('Arial', 16, 'bold'),
            width=3,
            height=2
        ).pack(side=tk.LEFT, padx=5)

        # Repeticiones con controles táctiles
        tk.Label(
            config_frame,
            text="🔄 Cuántas veces repetir:",
            fg='#ffffff',
            bg='#111111',
            font=('Arial', 11, 'bold')
        ).pack(pady=(0, 5))

        veces_frame = tk.Frame(config_frame, bg='#111111')
        veces_frame.pack(pady=(0, 15))

        tk.Button(
            veces_frame,
            text="➖",
            command=lambda: self.cambiar_repeticiones(-1),
            bg='#cc0000',
            fg='white',
            font=('Arial', 16, 'bold'),
            width=3,
            height=2
        ).pack(side=tk.LEFT, padx=5)

        self.var_veces = tk.StringVar(value="2")
        self.entry_veces = tk.Entry(
            veces_frame,
            textvariable=self.var_veces,
            width=8,
            justify=tk.CENTER,
            font=('Arial', 16, 'bold'),
            bg='#333333',
            fg='#ffffff'
        )
        self.entry_veces.pack(side=tk.LEFT, padx=5)

        tk.Button(
            veces_frame,
            text="➕",
            command=lambda: self.cambiar_repeticiones(1),
            bg='#00aa00',
            fg='white',
            font=('Arial', 16, 'bold'),
            width=3,
            height=2
        ).pack(side=tk.LEFT, padx=5)

        # VELOCIDADES
        velocidad_frame = tk.LabelFrame(
            content,
            text="🚀 VELOCIDADES",
            fg='#00ff88',
            bg='#111111',
            font=('Arial', 12, 'bold')
        )
        velocidad_frame.pack(fill=tk.X, pady=(0, 15))

        # Velocidad normal
        tk.Label(
            velocidad_frame,
            text="🎵 Velocidad normal:",
            fg='#ffffff',
            bg='#111111',
            font=('Arial', 11, 'bold')
        ).pack(pady=(15, 5))

        vel_normal_frame = tk.Frame(velocidad_frame, bg='#111111')
        vel_normal_frame.pack(pady=(0, 10))

        tk.Button(
            vel_normal_frame,
            text="➖",
            command=lambda: self.cambiar_velocidad_normal(-0.1),
            bg='#cc0000',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=3,
            height=2
        ).pack(side=tk.LEFT, padx=5)

        self.var_vel_normal = tk.StringVar(value="1.0")
        self.entry_vel_normal = tk.Entry(
            vel_normal_frame,
            textvariable=self.var_vel_normal,
            width=8,
            justify=tk.CENTER,
            font=('Arial', 14, 'bold'),
            bg='#333333',
            fg='#ffffff'
        )
        self.entry_vel_normal.pack(side=tk.LEFT, padx=5)

        tk.Button(
            vel_normal_frame,
            text="➕",
            command=lambda: self.cambiar_velocidad_normal(0.1),
            bg='#00aa00',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=3,
            height=2
        ).pack(side=tk.LEFT, padx=5)

        # Velocidad repeticiones
        tk.Label(
            velocidad_frame,
            text="🔄 Velocidad repeticiones:",
            fg='#ffffff',
            bg='#111111',
            font=('Arial', 11, 'bold')
        ).pack(pady=(0, 5))

        vel_rep_frame = tk.Frame(velocidad_frame, bg='#111111')
        vel_rep_frame.pack(pady=(0, 15))

        tk.Button(
            vel_rep_frame,
            text="➖",
            command=lambda: self.cambiar_velocidad_repeticion(-0.1),
            bg='#cc0000',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=3,
            height=2
        ).pack(side=tk.LEFT, padx=5)

        self.var_vel_repeticion = tk.StringVar(value="1.50")
        self.entry_vel_repeticion = tk.Entry(
            vel_rep_frame,
            textvariable=self.var_vel_repeticion,
            width=8,
            justify=tk.CENTER,
            font=('Arial', 14, 'bold'),
            bg='#333333',
            fg='#ffffff'
        )
        self.entry_vel_repeticion.pack(side=tk.LEFT, padx=5)

        tk.Button(
            vel_rep_frame,
            text="➕",
            command=lambda: self.cambiar_velocidad_repeticion(0.1),
            bg='#00aa00',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=3,
            height=2
        ).pack(side=tk.LEFT, padx=5)

        # APLICAR CONFIGURACIÓN
        tk.Button(
            content,
            text="✅ APLICAR\nCONFIGURACIÓN",
            command=self.aplicar_configuracion_con_reinicio,
            bg='#ff6600',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=20,
            height=4,
            pady=10
        ).pack(pady=20)

        # Estado configuración
        self.label_config = tk.Label(
            content,
            text="Cada 5s, repetir 2 veces\nNormal: 1.0x | Rep: 1.50x",
            font=('Arial', 10),
            fg='#ffa500',
            bg='#000000',
            justify=tk.CENTER
        )
        self.label_config.pack(pady=(0, 15))

        # Configurar scroll
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def crear_pestaña_youtube(self):
        """Pestaña de YouTube"""
        frame_youtube = tk.Frame(self.notebook, bg='#000000')
        self.notebook.add(frame_youtube, text="📺 YOUTUBE")

        content = tk.Frame(frame_youtube, bg='#000000')
        content.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # DESCARGA YOUTUBE
        youtube_frame = tk.LabelFrame(
            content,
            text="📺 DESCARGA YOUTUBE",
            fg='#00ff88',
            bg='#111111',
            font=('Arial', 12, 'bold')
        )
        youtube_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Label(
            youtube_frame,
            text="📋 URL de YouTube:",
            fg='#ffffff',
            bg='#111111',
            font=('Arial', 11, 'bold')
        ).pack(pady=(15, 5))

        self.entry_youtube = tk.Entry(
            youtube_frame,
            font=('Arial', 12),
            bg='#333333',
            fg='#ffffff',
            width=35
        )
        self.entry_youtube.pack(pady=(0, 15), padx=10)

        botones_youtube = tk.Frame(youtube_frame, bg='#111111')
        botones_youtube.pack(pady=(0, 15))

        self.btn_descargar = tk.Button(
            botones_youtube,
            text="📥\nDESCARGAR",
            command=self.descargar_youtube,
            bg='#ff0000',
            fg='white',
            font=('Arial', 12, 'bold'),
            width=10,
            height=4
        )
        self.btn_descargar.pack(side=tk.LEFT, padx=5)

        self.btn_ejemplo = tk.Button(
            botones_youtube,
            text="💡\nEJEMPLO",
            command=self.mostrar_ejemplo,
            bg='#666666',
            fg='white',
            font=('Arial', 12, 'bold'),
            width=10,
            height=4
        )
        self.btn_ejemplo.pack(side=tk.LEFT, padx=5)

        # Estado descarga
        self.label_descarga = tk.Label(
            youtube_frame,
            text="💡 Los archivos se guardan en AudiosYouTube/",
            font=('Arial', 10),
            fg='#ffa500',
            bg='#111111',
            wraplength=300,
            justify=tk.CENTER
        )
        self.label_descarga.pack(pady=(0, 15))

        # ORGANIZACIÓN
        organizacion_frame = tk.LabelFrame(
            content,
            text="🗂️ ORGANIZACIÓN",
            fg='#00ff88',
            bg='#111111',
            font=('Arial', 12, 'bold')
        )
        organizacion_frame.pack(fill=tk.X)

        botones_org = tk.Frame(organizacion_frame, bg='#111111')
        botones_org.pack(pady=15)

        tk.Button(
            botones_org,
            text="📂\nABRIR\nYOUTUBE",
            command=self.abrir_carpeta_youtube,
            bg='#0066cc',
            fg='white',
            font=('Arial', 11, 'bold'),
            width=8,
            height=4
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            botones_org,
            text="🧹\nLIMPIAR\nTEMP",
            command=self.limpiar_archivos_temporales,
            bg='#cc6600',
            fg='white',
            font=('Arial', 11, 'bold'),
            width=8,
            height=4
        ).pack(side=tk.LEFT, padx=5)

    def crear_pestaña_estado(self):
        """Pestaña de estado detallado"""
        frame_estado = tk.Frame(self.notebook, bg='#000000')
        self.notebook.add(frame_estado, text="📊 ESTADO")

        content = tk.Frame(frame_estado, bg='#000000')
        content.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # ESTADO DETALLADO
        estado_frame = tk.LabelFrame(
            content,
            text="📊 ESTADO DETALLADO",
            fg='#00ff88',
            bg='#111111',
            font=('Arial', 12, 'bold')
        )
        estado_frame.pack(fill=tk.X, pady=(0, 15))

        self.label_estado_detallado = tk.Label(
            estado_frame,
            text="Sistema iniciado\nEsperando archivo...",
            font=('Arial', 11, 'bold'),
            fg='#ffffff',
            bg='#111111',
            justify=tk.CENTER
        )
        self.label_estado_detallado.pack(pady=15)

        # PROGRESO DETALLADO
        progreso_detallado_frame = tk.LabelFrame(
            content,
            text="📈 PROGRESO DETALLADO",
            fg='#00ff88',
            bg='#111111',
            font=('Arial', 12, 'bold')
        )
        progreso_detallado_frame.pack(fill=tk.X, pady=(0, 15))

        self.label_progreso_detallado = tk.Label(
            progreso_detallado_frame,
            text="Segmento: 0/0\nRepetición: 0/0\nVelocidad: --",
            font=('Arial', 10),
            fg='#ffa500',
            bg='#111111',
            justify=tk.CENTER
        )
        self.label_progreso_detallado.pack(pady=15)

        # TIEMPO DETALLADO
        tiempo_frame = tk.LabelFrame(
            content,
            text="⏰ TIEMPO",
            fg='#00ff88',
            bg='#111111',
            font=('Arial', 12, 'bold')
        )
        tiempo_frame.pack(fill=tk.X)

        self.label_tiempo_segmento = tk.Label(
            tiempo_frame,
            text="Segmento: 0:00 / 0:00",
            font=('Arial', 10),
            fg='#00ccff',
            bg='#111111'
        )
        self.label_tiempo_segmento.pack(pady=(15, 5))

        self.label_tiempo_total = tk.Label(
            tiempo_frame,
            text="Total: 0:00 / 0:00",
            font=('Arial', 10),
            fg='#00ff88',
            bg='#111111'
        )
        self.label_tiempo_total.pack(pady=(0, 15))

    # Métodos de control táctil
    def cambiar_intervalo(self, delta):
        """Cambia el intervalo con botones táctiles"""
        try:
            valor_actual = int(self.var_intervalo.get())
            nuevo_valor = max(1, valor_actual + delta)
            self.var_intervalo.set(str(nuevo_valor))
        except:
            self.var_intervalo.set("5")

    def cambiar_repeticiones(self, delta):
        """Cambia las repeticiones con botones táctiles"""
        try:
            valor_actual = int(self.var_veces.get())
            nuevo_valor = max(1, valor_actual + delta)
            self.var_veces.set(str(nuevo_valor))
        except:
            self.var_veces.set("2")

    def cambiar_velocidad_normal(self, delta):
        """Cambia la velocidad normal con botones táctiles"""
        try:
            valor_actual = float(self.var_vel_normal.get())
            nuevo_valor = max(0.1, round(valor_actual + delta, 1))
            self.var_vel_normal.set(str(nuevo_valor))
        except:
            self.var_vel_normal.set("1.0")

    def cambiar_velocidad_repeticion(self, delta):
        """Cambia la velocidad de repetición con botones táctiles"""
        try:
            valor_actual = float(self.var_vel_repeticion.get())
            nuevo_valor = max(0.1, round(valor_actual + delta, 1))
            self.var_vel_repeticion.set(str(nuevo_valor))
        except:
            self.var_vel_repeticion.set("1.50")

    # Los siguientes métodos son idénticos al 010 pero adaptados para mobile
    def limpiar_nombre_archivo(self, titulo):
        """Limpia el título para usar como nombre de archivo"""
        titulo_limpio = re.sub(r'[<>:"/\\|?*]', '', titulo)
        titulo_limpio = re.sub(r'[^\w\s-]', '', titulo_limpio).strip()
        titulo_limpio = titulo_limpio[:50].replace(' ', '_')
        return titulo_limpio if titulo_limpio else "youtube_audio"

    def obtener_info_video(self, url):
        """Obtiene información del video de YouTube"""
        try:
            comando = [
                "yt-dlp",
                "--get-title",
                "--get-id",
                url
            ]
            resultado = subprocess.run(comando, capture_output=True, text=True)

            if resultado.returncode == 0:
                lineas = resultado.stdout.strip().split('\n')
                if len(lineas) >= 2:
                    titulo = lineas[0]
                    video_id = lineas[1]
                    return titulo, video_id

            return None, None
        except Exception as e:
            print(f"Error obteniendo info del video: {e}")
            return None, None

    def abrir_carpeta_youtube(self):
        """Abre la carpeta de archivos de YouTube"""
        try:
            if os.path.exists(self.carpeta_youtube):
                os.startfile(self.carpeta_youtube)
            else:
                messagebox.showinfo("Carpeta vacía", "La carpeta AudiosYouTube se creará cuando descargues el primer video")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la carpeta: {e}")

    def limpiar_archivos_temporales(self):
        """Limpia archivos temporales y de segmentos"""
        try:
            count = 0

            if os.path.exists(self.carpeta_segmentos):
                for archivo in os.listdir(self.carpeta_segmentos):
                    ruta_archivo = os.path.join(self.carpeta_segmentos, archivo)
                    if os.path.isfile(ruta_archivo):
                        os.remove(ruta_archivo)
                        count += 1

            self.limpiar_segmentos_temporales()

            messagebox.showinfo("Limpieza completada", f"Se eliminaron {count} archivos temporales")

        except Exception as e:
            messagebox.showerror("Error", f"Error limpiando archivos: {e}")

    def seleccionar_archivo_youtube(self):
        """Selecciona un archivo de la carpeta YouTube"""
        try:
            if not os.path.exists(self.carpeta_youtube):
                messagebox.showinfo("Carpeta vacía", "Primero descarga algún audio de YouTube")
                return

            archivo = filedialog.askopenfilename(
                title="Seleccionar archivo de AudiosYouTube",
                initialdir=self.carpeta_youtube,
                filetypes=[
                    ("Archivos WAV", "*.wav"),
                    ("Todos", "*.*")
                ]
            )

            if archivo:
                if not archivo.lower().endswith('.wav'):
                    messagebox.showwarning(
                        "Formato no compatible",
                        "Este reproductor solo funciona con archivos WAV."
                    )
                    return
                self.cargar_archivo(archivo)

        except Exception as e:
            messagebox.showerror("Error", f"Error seleccionando archivo: {e}")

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
            "4. Pégala aquí y presiona 'DESCARGAR'\n\n"
            "✅ SE GUARDARÁ EN: AudiosYouTube/"
        )

    def verificar_dependencias(self):
        """Verifica que las dependencias estén disponibles"""
        errores = []

        try:
            subprocess.run(["yt-dlp", "--version"], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            errores.append("yt-dlp no está instalado. Ejecuta: pip install yt-dlp")

        if not os.path.exists(self.ffmpeg_path):
            errores.append(f"ffmpeg no encontrado en: {self.ffmpeg_path}")

        return errores

    def descargar_youtube(self):
        """Descarga audio desde YouTube con organización"""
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

        errores = self.verificar_dependencias()
        if errores:
            messagebox.showerror(
                "Dependencias faltantes",
                "❌ FALTAN DEPENDENCIAS:\n\n" + "\n".join(errores) +
                "\n\n💡 SOLUCIÓN:\n"
                "1. pip install yt-dlp\n"
                "2. Verificar que ffmpeg esté en C:\\ffmpeg\\bin\\ffmpeg.exe"
            )
            return

        self.descargando = True
        self.btn_descargar.config(state=tk.DISABLED)
        self.label_descarga.config(text="📥 Descargando...")

        hilo_descarga = threading.Thread(target=self.proceso_descarga_organizada, args=(url,), daemon=True)
        hilo_descarga.start()

    def proceso_descarga_organizada(self, url):
        """Proceso de descarga organizada de YouTube"""
        try:
            self.root.after(0, lambda: self.label_descarga.config(text="🔍 Obteniendo información..."))
            titulo, video_id = self.obtener_info_video(url)

            if not titulo:
                titulo = "youtube_audio"
                video_id = "unknown"

            fecha_actual = datetime.now().strftime("%Y%m%d_%H%M%S")
            titulo_limpio = self.limpiar_nombre_archivo(titulo)
            nombre_archivo = f"{fecha_actual}_{titulo_limpio}_{video_id}"

            archivo_destino = os.path.join(self.carpeta_youtube, f"{nombre_archivo}.%(ext)s")

            comando = [
                "yt-dlp",
                "-x",
                "--audio-format", "wav",
                "--audio-quality", "0",
                "--ffmpeg-location", self.ffmpeg_path,
                "-o", archivo_destino,
                url
            ]

            self.root.after(0, lambda: self.label_descarga.config(text="⏳ Descargando y convirtiendo..."))

            resultado = subprocess.run(comando, capture_output=True, text=True)

            if resultado.returncode == 0:
                archivo_descargado = None
                patron = f"{nombre_archivo}.wav"
                ruta_completa = os.path.join(self.carpeta_youtube, patron)

                if os.path.exists(ruta_completa):
                    archivo_descargado = ruta_completa
                else:
                    for archivo in os.listdir(self.carpeta_youtube):
                        if archivo.startswith(f"{fecha_actual}_{titulo_limpio}") and archivo.endswith(".wav"):
                            archivo_descargado = os.path.join(self.carpeta_youtube, archivo)
                            break

                if archivo_descargado and os.path.exists(archivo_descargado):
                    self.root.after(0, lambda: self.cargar_archivo_descargado_organizado(archivo_descargado, titulo))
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

    def cargar_archivo_descargado_organizado(self, archivo_descargado, titulo_original):
        """Carga el archivo descargado y organizado de YouTube"""
        try:
            self.cargar_archivo(archivo_descargado)
            nombre_archivo = os.path.basename(archivo_descargado)

            self.label_descarga.config(text=f"✅ '{titulo_original[:30]}...' descargado")

            messagebox.showinfo(
                "Descarga Completada",
                f"🎉 ¡Éxito!\n\n"
                f"✅ Audio: '{titulo_original[:40]}...'\n"
                f"✅ Guardado en: AudiosYouTube/\n"
                f"📁 Archivo: {nombre_archivo}\n"
                f"✅ Listo para reproducir"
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
                    "Este reproductor solo funciona con archivos WAV."
                )
                return
            self.cargar_archivo(archivo)

    def cargar_archivo(self, archivo):
        """Carga el archivo WAV y crea segmentación física - CON REINICIO COMPLETO"""
        try:
            print(f"📁 Cargando archivo: {archivo}")

            self.detener_completo()

            self.label_estado.config(text="Cargando archivo...")
            self.label_estado_detallado.config(text="Cargando archivo...\nEspere por favor")
            self.root.update()

            with wave.open(archivo, 'rb') as wav_file:
                self.channels = wav_file.getnchannels()
                self.sample_width = wav_file.getsampwidth()
                self.sample_rate = wav_file.getframerate()
                frames_total = wav_file.getnframes()

                self.datos_audio = wav_file.readframes(frames_total)

            self.archivo_actual = archivo
            nombre = os.path.basename(archivo)

            self.limpiar_segmentos_temporales()
            self.crear_segmentacion_wav()

            # Actualizar interfaz móvil
            self.label_archivo.config(text=f"📁 {nombre[:30]}{'...' if len(nombre) > 30 else ''}")
            self.habilitar_controles()

            self.label_estado.config(text="Archivo cargado. ¡Listo!")
            self.label_estado_detallado.config(text=f"Archivo cargado:\n{nombre[:40]}{'...' if len(nombre) > 40 else ''}")
            print(f"✅ Archivo cargado correctamente: {nombre}")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el archivo WAV:\n{str(e)}")

    def crear_segmentacion_wav(self):
        """Crea archivos WAV físicos reales para cada segmento con velocidades"""
        try:
            frames_por_segundo = self.sample_rate * self.channels * self.sample_width
            bytes_por_segundo = frames_por_segundo

            total_bytes = len(self.datos_audio)
            bytes_por_segmento = int(bytes_por_segundo * self.intervalo_segundos)

            self.total_segmentos = int(total_bytes // bytes_por_segmento)
            if total_bytes % bytes_por_segmento > 0:
                self.total_segmentos += 1

            self.duracion_total_segundos = len(self.datos_audio) / bytes_por_segundo

            self.segmentos_archivos = []
            self.segmentos_velocidad = []

            for i in range(self.total_segmentos):
                inicio_byte = i * bytes_por_segmento
                fin_byte = min((i + 1) * bytes_por_segmento, total_bytes)

                datos_segmento = self.datos_audio[inicio_byte:fin_byte]

                archivo_normal = os.path.join(self.carpeta_segmentos, f"seg_normal_{i+1}.wav")
                with wave.open(archivo_normal, 'wb') as wav_normal:
                    wav_normal.setnchannels(self.channels)
                    wav_normal.setsampwidth(self.sample_width)
                    wav_normal.setframerate(int(self.sample_rate * self.velocidad_reproduccion))
                    wav_normal.writeframes(datos_segmento)

                archivo_lento = os.path.join(self.carpeta_segmentos, f"seg_lento_{i+1}.wav")
                with wave.open(archivo_lento, 'wb') as wav_lento:
                    wav_lento.setnchannels(self.channels)
                    wav_lento.setsampwidth(self.sample_width)
                    wav_lento.setframerate(int(self.sample_rate * self.velocidad_repeticion))
                    wav_lento.writeframes(datos_segmento)

                self.segmentos_archivos.append(archivo_normal)
                self.segmentos_velocidad.append(archivo_lento)

                # Actualizar progreso móvil
                self.label_estado.config(text=f"Creando segmento {i+1}/{self.total_segmentos}...")
                self.label_estado_detallado.config(text=f"Creando segmentación...\nSegmento {i+1}/{self.total_segmentos}")
                self.root.update()

            print(f"✅ {self.total_segmentos} segmentos creados en {self.carpeta_segmentos}")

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

    def aplicar_configuracion_con_reinicio(self):
        """Aplica la configuración con reinicio completo"""
        try:
            nuevo_intervalo = int(self.var_intervalo.get())
            nueva_repeticion = int(self.var_veces.get())
            nueva_vel_normal = float(self.var_vel_normal.get())
            nueva_vel_repeticion = float(self.var_vel_repeticion.get())

            if nuevo_intervalo <= 0 or nueva_repeticion <= 0:
                raise ValueError("Los valores deben ser mayores a 0")
            if nueva_vel_normal <= 0 or nueva_vel_repeticion <= 0:
                raise ValueError("Las velocidades deben ser mayores a 0")

            self.detener_completo()

            with self.lock_configuracion:
                self.intervalo_segundos = nuevo_intervalo
                self.veces_repeticion = nueva_repeticion
                self.velocidad_reproduccion = nueva_vel_normal
                self.velocidad_repeticion = nueva_vel_repeticion

            if self.datos_audio and self.archivo_actual:
                self.label_estado.config(text="Re-configurando...")
                self.label_estado_detallado.config(text="Aplicando nueva\nconfiguración...")
                self.root.update()

                self.limpiar_segmentos_temporales()
                self.crear_segmentacion_wav()

                nombre = os.path.basename(self.archivo_actual)
                self.label_archivo.config(text=f"📁 {nombre[:30]}{'...' if len(nombre) > 30 else ''}")

            self.actualizar_labels_configuracion()

            messagebox.showinfo(
                "Configuración Aplicada",
                f"✅ ¡Nuevos parámetros aplicados!\n\n"
                f"Intervalo: {self.intervalo_segundos}s\n"
                f"Repeticiones: {self.veces_repeticion} veces\n"
                f"Velocidad normal: {self.velocidad_reproduccion}x\n"
                f"Velocidad repeticiones: {self.velocidad_repeticion}x"
            )

        except ValueError as e:
            messagebox.showerror("Error", f"Error en valores: {str(e)}")

    def actualizar_labels_configuracion(self):
        """Actualiza los labels de configuración"""
        self.label_config.config(
            text=f"Cada {self.intervalo_segundos}s, repetir {self.veces_repeticion} veces\n"
                 f"Normal: {self.velocidad_reproduccion}x | Rep: {self.velocidad_repeticion}x"
        )

    def habilitar_controles(self):
        """Habilita los controles cuando hay un archivo cargado"""
        self.btn_reproducir.config(state=tk.NORMAL)
        self.btn_pausar.config(state=tk.NORMAL)
        self.btn_detener.config(state=tk.NORMAL)

    def toggle_reproduccion(self):
        """Inicia la reproducción"""
        if not self.archivo_actual or not self.segmentos_archivos:
            messagebox.showwarning("Advertencia", "Primero selecciona un archivo o descarga de YouTube")
            return

        if not self.reproduciendo:
            self.iniciar_reproduccion()

    def iniciar_reproduccion(self):
        """Inicia la reproducción con segmentación física y velocidades"""
        print("▶️ Iniciando reproducción (Mobile)...")

        self.reproduciendo = True
        self.pausado = False
        self.detener_hilo = False

        # Reiniciar contadores
        self.segmento_actual = 0
        self.repeticion_actual = 0
        self.tiempo_total_transcurrido = 0
        self.tiempo_transcurrido_segundos = 0
        self.tiempo_segmento_actual = 0
        self.en_reproduccion_normal = True
        self.repeticiones_completadas = 0

        # Actualizar botones móviles
        self.btn_reproducir.config(text="🔄\nREPRODUC.", state=tk.DISABLED)
        self.btn_pausar.config(state=tk.NORMAL)
        self.btn_detener.config(state=tk.NORMAL)

        self.label_estado.config(text="Reproduciendo...")
        self.label_estado_detallado.config(text="Reproduciendo...\nControlando segmentos")

        # Hilo de control con segmentación física
        self.hilo_control = threading.Thread(target=self.control_reproduccion_velocidad, daemon=True)
        self.hilo_control.start()

    def pausar_continuar(self):
        """Pausa/continúa la reproducción sin reiniciar"""
        if not self.reproduciendo:
            return

        if self.pausado:
            self.pausado = False
            pygame.mixer.music.unpause()
            self.btn_pausar.config(text="⏸️\nPAUSAR")
            self.label_estado.config(text="Reproduciendo...")
            self.label_estado_detallado.config(text="Reproduciendo...\nContinuando")
        else:
            self.pausado = True
            pygame.mixer.music.pause()
            self.btn_pausar.config(text="▶️\nCONTINUAR")
            self.label_estado.config(text="Pausado")
            self.label_estado_detallado.config(text="Pausado\nPresiona CONTINUAR")

    def detener_completo(self):
        """Detiene COMPLETAMENTE y reinicia estados de reproducción"""
        print("⏹️ Deteniendo completamente (Mobile)...")

        self.reproduciendo = False
        self.pausado = False
        self.detener_hilo = True

        try:
            pygame.mixer.music.stop()
        except:
            pass

        if self.hilo_control and self.hilo_control.is_alive():
            self.hilo_control.join(timeout=2.0)

        self.hilo_control = None

        # REINICIAR ESTADOS DE REPRODUCCIÓN
        self.segmento_actual = 0
        self.repeticion_actual = 0
        self.tiempo_total_transcurrido = 0
        self.tiempo_transcurrido_segundos = 0
        self.tiempo_segmento_actual = 0
        self.repeticiones_completadas = 0

        # Actualizar interfaz móvil
        self.btn_reproducir.config(text="▶️\nREPRODUCIR", state=tk.NORMAL if self.archivo_actual else tk.DISABLED)
        self.btn_pausar.config(text="⏸️\nPAUSAR", state=tk.NORMAL if self.archivo_actual else tk.DISABLED)
        self.label_estado.config(text="Detenido - Estados reiniciados")
        self.label_estado_detallado.config(text="Detenido\nEstados reiniciados")

        # Actualizar displays
        self.actualizar_displays_reinicio()

        print("✅ Detención completa terminada (Mobile)")

    def reiniciar_todo(self):
        """Reinicia TODO el sistema a estado inicial"""
        respuesta = messagebox.askyesno(
            "Reiniciar Todo",
            "🔄 REINICIO COMPLETO DEL SISTEMA\n\n"
            "Esto reiniciará:\n"
            "• Archivo cargado actual\n"
            "• Todos los parámetros\n"
            "• Segmentación y memoria\n"
            "• Estados de reproducción\n\n"
            "¿Continuar?"
        )

        if respuesta:
            print("🔄 Reinicio completo iniciado (Mobile)...")

            self.detener_completo()
            self.limpiar_segmentos_temporales()
            self.inicializar_pygame()
            self.reiniciar_estados_completo()
            self.resetear_interfaz()

            messagebox.showinfo(
                "Reinicio Completado",
                "🎉 ¡Sistema completamente reiniciado!\n\n"
                "✅ Memoria limpiada\n"
                "✅ Estados reiniciados\n"
                "✅ Listo para cargar nuevo archivo"
            )

            print("✅ Reinicio completo terminado (Mobile)")

    def resetear_interfaz(self):
        """Resetea la interfaz a estado inicial"""
        # Variables de interfaz
        self.var_intervalo.set("5")
        self.var_veces.set("2")
        self.var_vel_normal.set("1.0")
        self.var_vel_repeticion.set("1.50")

        # Labels móviles
        self.label_archivo.config(text="Ningún archivo seleccionado")
        self.label_estado.config(text="Sistema reiniciado")
        self.label_estado_detallado.config(text="Sistema reiniciado\nEsperando archivo...")
        self.label_config.config(text="Cada 5s, repetir 2 veces\nNormal: 1.0x | Rep: 1.50x")

        # Botones
        self.btn_reproducir.config(text="▶️\nREPRODUCIR", state=tk.DISABLED)
        self.btn_pausar.config(text="⏸️\nPAUSAR", state=tk.DISABLED)
        self.btn_detener.config(state=tk.DISABLED)

        # Displays de tiempo
        self.actualizar_displays_reinicio()

    def actualizar_displays_reinicio(self):
        """Actualiza los displays después del reinicio"""
        self.label_progreso.config(text="Segmento: 0/0\nRepetición: 0/0")
        self.label_progreso_detallado.config(text="Segmento: 0/0\nRepetición: 0/0\nVelocidad: --")
        self.label_tiempo_segmento.config(text="Segmento: 0:00 / 0:00")
        self.label_tiempo_total.config(text="Total: 0:00 / 0:00")

    def control_reproduccion_velocidad(self):
        """Control principal con velocidades diferentes - MEJORADO"""
        while self.reproduciendo and not self.detener_hilo:
            if self.segmento_actual >= self.total_segmentos:
                self.root.after(0, self.reproduccion_completada)
                break

            try:
                if self.detener_hilo:
                    break

                # Primera reproducción (velocidad normal)
                archivo_normal = self.segmentos_archivos[self.segmento_actual]
                pygame.mixer.music.load(archivo_normal)

                self.root.after(0, lambda: self.label_estado.config(
                    text=f"Segmento {self.segmento_actual + 1} - Primera"
                ))
                self.root.after(0, lambda: self.label_estado_detallado.config(
                    text=f"Segmento {self.segmento_actual + 1}\nPrimera reproducción"
                ))

                pygame.mixer.music.play()

                while pygame.mixer.music.get_busy() and self.reproduciendo and not self.detener_hilo:
                    if not self.pausado:
                        self.tiempo_total_transcurrido += 0.1
                        self.tiempo_transcurrido_segundos += 0.1
                        self.tiempo_segmento_actual += 0.1
                        self.actualizar_progreso("Normal")
                        self.actualizar_tiempos()
                    time.sleep(0.1)

                if self.detener_hilo:
                    break

                # Repeticiones (velocidad lenta)
                archivo_lento = self.segmentos_velocidad[self.segmento_actual]

                for repeticion in range(self.veces_repeticion):
                    if not self.reproduciendo or self.detener_hilo:
                        break

                    self.repeticiones_completadas = repeticion + 1

                    self.root.after(0, lambda: self.label_estado.config(
                        text=f"Segmento {self.segmento_actual + 1} - Rep {self.repeticiones_completadas}"
                    ))
                    self.root.after(0, lambda: self.label_estado_detallado.config(
                        text=f"Segmento {self.segmento_actual + 1}\nRepetición {self.repeticiones_completadas}"
                    ))

                    pygame.mixer.music.load(archivo_lento)
                    pygame.mixer.music.play()

                    while pygame.mixer.music.get_busy() and self.reproduciendo and not self.detener_hilo:
                        if not self.pausado:
                            self.tiempo_total_transcurrido += 0.1
                            self.tiempo_transcurrido_segundos += 0.1
                            self.actualizar_progreso("Repetición")
                            self.actualizar_tiempos()
                        time.sleep(0.1)

                    if self.detener_hilo:
                        break

                    if repeticion < self.veces_repeticion - 1:
                        for _ in range(3):
                            if self.detener_hilo:
                                break
                            time.sleep(0.1)

                if self.detener_hilo:
                    break

                # Avanzar al siguiente segmento
                self.segmento_actual += 1
                self.repeticiones_completadas = 0
                self.tiempo_segmento_actual = 0

                # Pausa entre segmentos
                for _ in range(5):
                    if self.detener_hilo:
                        break
                    time.sleep(0.1)

            except Exception as e:
                print(f"Error reproduciendo segmento {self.segmento_actual + 1}: {e}")
                break

    def actualizar_progreso(self, tipo_reproduccion):
        """Actualiza el progreso en tiempo real"""
        velocidad_actual = self.velocidad_reproduccion if tipo_reproduccion == "Normal" else self.velocidad_repeticion

        self.root.after(0, lambda: self.label_progreso.config(
            text=f"Segmento: {self.segmento_actual + 1}/{self.total_segmentos}\nRepetición: {self.repeticiones_completadas}/{self.veces_repeticion}"
        ))

        self.root.after(0, lambda: self.label_progreso_detallado.config(
            text=f"Segmento: {self.segmento_actual + 1}/{self.total_segmentos}\nRepetición: {self.repeticiones_completadas}/{self.veces_repeticion}\nVelocidad: {velocidad_actual}x"
        ))

    def actualizar_tiempos(self):
        """Actualiza la información de tiempo"""
        tiempo_seg_str = self.formatear_tiempo(self.tiempo_segmento_actual)
        tiempo_seg_total_str = self.formatear_tiempo(self.intervalo_segundos)

        tiempo_total_str = self.formatear_tiempo(self.tiempo_transcurrido_segundos)
        duracion_total_str = self.formatear_tiempo(self.duracion_total_segundos)

        self.root.after(0, lambda: self.label_tiempo_segmento.config(
            text=f"Segmento: {tiempo_seg_str} / {tiempo_seg_total_str}"
        ))

        self.root.after(0, lambda: self.label_tiempo_total.config(
            text=f"Total: {tiempo_total_str} / {duracion_total_str}"
        ))

    def formatear_tiempo(self, segundos):
        """Convierte segundos a formato MM:SS"""
        minutos = int(segundos // 60)
        segundos_restantes = int(segundos % 60)
        return f"{minutos}:{segundos_restantes:02d}"

    def reproduccion_completada(self):
        """Se ejecuta cuando termina toda la reproducción"""
        self.reproduciendo = False
        self.btn_reproducir.config(text="▶️\nREPRODUCIR", state=tk.NORMAL)
        self.btn_pausar.config(text="⏸️\nPAUSAR")
        self.label_estado.config(text="✅ Reproducción completada")
        self.label_estado_detallado.config(text="✅ Reproducción\ncompletada")

    def run(self):
        """Ejecuta la aplicación"""
        self.root.protocol("WM_DELETE_WINDOW", self.al_cerrar)
        self.root.mainloop()

    def al_cerrar(self):
        """Cierra la aplicación"""
        self.detener_completo()
        self.limpiar_segmentos_temporales()

        pygame.mixer.quit()
        self.root.destroy()

if __name__ == "__main__":
    print("📱 Iniciando Reproductor Mobile 010...")
    print("🔄 Con reinicio completo de estados")
    print("📱 Interfaz adaptada para móvil")
    print("👆 Controles táctiles grandes")
    print("📺 Con descarga de YouTube organizada")
    print("🗂️ Archivos organizados por carpetas")
    print("🚀 Con control de velocidad avanzado")
    try:
        app = ReproductorMobile010()
        app.run()
    except Exception as e:
        print(f"❌ Error: {e}")
        input("Presiona Enter para continuar...")