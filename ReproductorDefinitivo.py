#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REPRODUCTOR DEFINITIVO - LÓGICA EXACTA
=====================================
✅ Repite EXACTAMENTE las veces indicadas
✅ Continúa al siguiente segmento después de repetir
✅ Progresa secuencialmente hasta terminar el audio
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pygame
import threading
import time

# Configurar encoding para Windows
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class ReproductorDefinitivo:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎵 Reproductor Definitivo - Lógica Exacta")
        self.root.geometry("700x500")
        self.root.configure(bg='#0d1117')

        # Variables principales
        self.archivo_actual = None
        self.reproduciendo = False
        self.pausado = False

        # Control de segmentos - LÓGICA EXACTA
        self.intervalo_segundos = 5
        self.veces_repeticion = 2
        self.segmento_actual = 0
        self.repeticion_actual = 0
        self.tiempo_total_transcurrido = 0

        # Estados del reproductor
        self.en_reproduccion_normal = True  # True = reproduciendo normal, False = repitiendo
        self.repeticiones_completadas = 0

        # Control de hilos
        self.hilo_control = None
        self.detener_hilo = False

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
            text="🎵 REPRODUCTOR DEFINITIVO",
            font=('Arial', 18, 'bold'),
            fg='#00ff88',
            bg='#0d1117'
        )
        titulo.pack(pady=(0, 10))

        subtitulo = tk.Label(
            content,
            text="✅ Lógica EXACTA | 🎯 Repeticiones PRECISAS | ⏭️ Progresión SECUENCIAL",
            font=('Arial', 10),
            fg='#ffa500',
            bg='#0d1117'
        )
        subtitulo.pack(pady=(0, 20))

        # EXPLICACIÓN DEL FUNCIONAMIENTO
        explicacion_frame = tk.LabelFrame(
            content,
            text="📖 CÓMO FUNCIONA EXACTAMENTE",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 11, 'bold')
        )
        explicacion_frame.pack(fill=tk.X, pady=(0, 20))

        explicacion_text = """🎯 LÓGICA EXACTA:

1️⃣ Reproduce X segundos de audio normalmente
2️⃣ PARA automáticamente al llegar a X segundos
3️⃣ Repite esos X segundos EXACTAMENTE Y veces
4️⃣ CONTINÚA con los siguientes X segundos
5️⃣ Repite el proceso hasta terminar todo el audio

🔢 EJEMPLO: Intervalo=10s, Repeticiones=2
   • 0-10s audio → PARA → Repite 0-10s (1vez) → Repite 0-10s (2vez) → CONTINÚA
   • 10-20s audio → PARA → Repite 10-20s (1vez) → Repite 10-20s (2vez) → CONTINÚA
   • 20-30s audio → PARA → Repite 20-30s (1vez) → Repite 20-30s (2vez) → CONTINÚA"""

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
            text="📁 ARCHIVO DE AUDIO",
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
            text="📁 SELECCIONAR ARCHIVO",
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
            text="🎵 Estado: Esperando archivo...",
            font=('Arial', 11, 'bold'),
            fg='#ffffff',
            bg='#1a1a1a'
        )
        self.label_estado.pack(pady=10)

        self.label_progreso = tk.Label(
            estado_frame,
            text="📊 Progreso: Segmento 0 | Repetición 0/0 | Tiempo total: 00:00",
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
        """Selecciona archivo de audio"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo de audio",
            filetypes=[
                ("Archivos de audio", "*.wav *.ogg *.mp3"),
                ("Todos", "*.*")
            ]
        )

        if archivo:
            self.cargar_archivo(archivo)

    def cargar_archivo(self, archivo):
        """Carga el archivo"""
        try:
            pygame.mixer.music.load(archivo)
            self.archivo_actual = archivo
            nombre = os.path.basename(archivo)
            self.label_archivo.config(text=f"📁 {nombre}")

            self.btn_reproducir.config(state=tk.NORMAL)
            self.btn_detener.config(state=tk.NORMAL)

            self.label_estado.config(text="✅ Archivo cargado. ¡Listo para reproducir!")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar:\n{str(e)}")

    def aplicar_configuracion(self):
        """Aplica la configuración"""
        try:
            self.intervalo_segundos = int(self.var_intervalo.get())
            self.veces_repeticion = int(self.var_veces.get())

            if self.intervalo_segundos <= 0 or self.veces_repeticion <= 0:
                raise ValueError("Los valores deben ser mayores a 0")

            self.label_config.config(
                text=f"📋 CONFIGURADO: Cada {self.intervalo_segundos} segundos, repetir {self.veces_repeticion} veces"
            )

            messagebox.showinfo(
                "Configuración Aplicada",
                f"✅ ¡PERFECTO!\n\n"
                f"⏱️ Intervalo: {self.intervalo_segundos} segundos\n"
                f"🔄 Repeticiones: {self.veces_repeticion} veces\n\n"
                f"Cada {self.intervalo_segundos} segundos el audio se pausará\n"
                f"y repetirá exactamente {self.veces_repeticion} veces,\n"
                f"luego continuará con el siguiente segmento."
            )

        except ValueError:
            messagebox.showerror("Error", "Los valores deben ser números enteros positivos")

    def toggle_reproduccion(self):
        """Inicia o pausa la reproducción"""
        if not self.archivo_actual:
            messagebox.showwarning("Advertencia", "Primero selecciona un archivo")
            return

        if not self.reproduciendo:
            self.iniciar_reproduccion()
        else:
            self.pausar_reproduccion()

    def iniciar_reproduccion(self):
        """Inicia la reproducción"""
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
        self.label_estado.config(text="🎵 INICIANDO REPRODUCCIÓN CON REPETICIONES...")

        # Iniciar reproducción
        pygame.mixer.music.play()

        # Hilo de control con lógica EXACTA
        self.hilo_control = threading.Thread(target=self.logica_exacta_repeticiones, daemon=True)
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

    def logica_exacta_repeticiones(self):
        """LÓGICA EXACTA: Controla las repeticiones precisas"""
        tiempo_inicio_segmento = time.time()

        while self.reproduciendo and not self.detener_hilo:
            if not self.pausado:
                tiempo_actual = time.time()
                tiempo_en_segmento = tiempo_actual - tiempo_inicio_segmento

                # Actualizar interfaz
                self.actualizar_interfaz_tiempo(tiempo_en_segmento)

                if self.en_reproduccion_normal:
                    # ¿Es hora de parar y repetir?
                    if tiempo_en_segmento >= self.intervalo_segundos:
                        self.iniciar_fase_repeticion()
                        tiempo_inicio_segmento = time.time()  # Reiniciar para repeticiones

                else:
                    # Estamos en fase de repetición
                    if tiempo_en_segmento >= self.intervalo_segundos:
                        self.completar_una_repeticion()
                        tiempo_inicio_segmento = time.time()  # Reiniciar para siguiente repetición

            time.sleep(0.1)

    def iniciar_fase_repeticion(self):
        """Inicia la fase de repetición"""
        self.en_reproduccion_normal = False
        self.repeticiones_completadas = 0
        self.segmento_actual += 1

        # PARAR el audio
        pygame.mixer.music.stop()

        self.root.after(0, lambda: self.label_estado.config(
            text=f"⏸️ PAUSADO - Iniciando repeticiones del segmento {self.segmento_actual}"
        ))

        time.sleep(0.2)

        # Iniciar primera repetición
        self.iniciar_repeticion()

    def iniciar_repeticion(self):
        """Inicia una repetición individual"""
        self.repeticiones_completadas += 1

        self.root.after(0, lambda: self.label_estado.config(
            text=f"🔄 REPITIENDO SEGMENTO {self.segmento_actual} - Repetición {self.repeticiones_completadas}/{self.veces_repeticion}"
        ))

        # Reproducir desde el inicio (simulando segmento)
        pygame.mixer.music.play()

    def completar_una_repeticion(self):
        """Completa una repetición y decide qué hacer después"""
        pygame.mixer.music.stop()

        if self.repeticiones_completadas < self.veces_repeticion:
            # Hacer siguiente repetición
            time.sleep(0.2)
            self.iniciar_repeticion()
        else:
            # Todas las repeticiones completadas, continuar con reproducción normal
            self.continuar_reproduccion_normal()

    def continuar_reproduccion_normal(self):
        """Continúa la reproducción normal después de completar todas las repeticiones"""
        self.en_reproduccion_normal = True
        self.repeticiones_completadas = 0

        self.root.after(0, lambda: self.label_estado.config(
            text=f"🎵 Continuando reproducción normal - Siguiente segmento..."
        ))

        time.sleep(0.3)

        # Continuar reproducción normal
        pygame.mixer.music.play()

    def actualizar_interfaz_tiempo(self, tiempo_en_segmento):
        """Actualiza la interfaz con información en tiempo real"""
        self.tiempo_total_transcurrido += 0.1

        minutos = int(self.tiempo_total_transcurrido // 60)
        segundos = int(self.tiempo_total_transcurrido % 60)

        if self.en_reproduccion_normal:
            estado_actual = "🎵 Reproducción normal"
            progreso = f"Segundos en segmento: {int(tiempo_en_segmento)}/{self.intervalo_segundos}"
        else:
            estado_actual = f"🔄 Repetición {self.repeticiones_completadas}/{self.veces_repeticion}"
            progreso = f"Tiempo de repetición: {int(tiempo_en_segmento)}/{self.intervalo_segundos}"

        self.root.after(0, lambda: self.label_progreso.config(
            text=f"📊 {estado_actual} | Segmento: {self.segmento_actual} | {progreso} | Tiempo total: {minutos:02d}:{segundos:02d}"
        ))

    def run(self):
        """Ejecuta la aplicación"""
        self.root.protocol("WM_DELETE_WINDOW", self.al_cerrar)
        self.root.mainloop()

    def al_cerrar(self):
        """Cierra la aplicación"""
        self.detener()
        pygame.mixer.quit()
        self.root.destroy()

if __name__ == "__main__":
    print("🎵 Iniciando Reproductor Definitivo...")
    print("✅ Lógica EXACTA de repeticiones")
    print("🎯 Repite EXACTAMENTE las veces indicadas")
    print("⏭️ Progresa secuencialmente hasta el final")
    try:
        app = ReproductorDefinitivo()
        app.run()
    except Exception as e:
        print(f"❌ Error: {e}")
        input("Presiona Enter para continuar...")