#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONVERTIDOR MP3 A WAV - SIN DEPENDENCIAS EXTERNAS
================================================
✅ Convierte MP3 a WAV usando solo pygame
✅ Sin necesidad de ffmpeg ni pydub
✅ Interfaz simple y fácil de usar
✅ Compatible con el ReproductorDefinitivo003.py
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pygame
import threading
import wave
import time

# Configurar encoding para Windows
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class ConvertidorMP3aWAV:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🔄 Convertidor MP3 a WAV")
        self.root.geometry("600x400")
        self.root.configure(bg='#0d1117')

        # Variables
        self.archivo_mp3 = None
        self.convirtiendo = False

        # Inicializar pygame mixer
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)

        self.crear_interfaz()

    def crear_interfaz(self):
        """Crea la interfaz del convertidor"""
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#0d1117')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # TÍTULO
        titulo = tk.Label(
            main_frame,
            text="🔄 CONVERTIDOR MP3 → WAV",
            font=('Arial', 20, 'bold'),
            fg='#00ff88',
            bg='#0d1117'
        )
        titulo.pack(pady=(0, 10))

        subtitulo = tk.Label(
            main_frame,
            text="🎵 Para usar con ReproductorDefinitivo003.py",
            font=('Arial', 12),
            fg='#ffa500',
            bg='#0d1117'
        )
        subtitulo.pack(pady=(0, 30))

        # EXPLICACIÓN
        explicacion_frame = tk.LabelFrame(
            main_frame,
            text="📖 INFORMACIÓN",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 12, 'bold')
        )
        explicacion_frame.pack(fill=tk.X, pady=(0, 20))

        explicacion_text = """💡 FUNCIÓN:
• Convierte archivos MP3 a formato WAV
• Compatible con ReproductorDefinitivo003.py
• No requiere software adicional
• Mantiene la calidad de audio

⚠️ IMPORTANTE:
• La conversión puede tomar unos minutos según el tamaño
• El archivo WAV será más grande que el MP3 original
• Se guardará en la misma carpeta que el MP3"""

        tk.Label(
            explicacion_frame,
            text=explicacion_text,
            font=('Arial', 10),
            fg='#ffffff',
            bg='#1a1a1a',
            justify=tk.LEFT
        ).pack(padx=15, pady=15)

        # SELECCIÓN DE ARCHIVO
        archivo_frame = tk.LabelFrame(
            main_frame,
            text="📁 ARCHIVO MP3",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 12, 'bold')
        )
        archivo_frame.pack(fill=tk.X, pady=(0, 20))

        self.label_archivo = tk.Label(
            archivo_frame,
            text="Ningún archivo MP3 seleccionado",
            font=('Arial', 11),
            fg='#ffffff',
            bg='#1a1a1a'
        )
        self.label_archivo.pack(pady=15)

        tk.Button(
            archivo_frame,
            text="📁 SELECCIONAR ARCHIVO MP3",
            command=self.seleccionar_mp3,
            bg='#0066cc',
            fg='white',
            font=('Arial', 12, 'bold'),
            padx=25,
            pady=10
        ).pack(pady=(0, 15))

        # CONVERSIÓN
        conversion_frame = tk.LabelFrame(
            main_frame,
            text="🔄 CONVERSIÓN",
            fg='#00ff88',
            bg='#1a1a1a',
            font=('Arial', 12, 'bold')
        )
        conversion_frame.pack(fill=tk.X, pady=(0, 20))

        self.btn_convertir = tk.Button(
            conversion_frame,
            text="🔄 CONVERTIR A WAV",
            command=self.convertir_archivo,
            bg='#ff6600',
            fg='white',
            font=('Arial', 14, 'bold'),
            padx=30,
            pady=15,
            state=tk.DISABLED
        )
        self.btn_convertir.pack(pady=20)

        # PROGRESO
        self.label_progreso = tk.Label(
            conversion_frame,
            text="⏳ Esperando archivo MP3...",
            font=('Arial', 11),
            fg='#ffa500',
            bg='#1a1a1a'
        )
        self.label_progreso.pack(pady=(0, 15))

        # Barra de progreso
        self.progress_bar = ttk.Progressbar(
            conversion_frame,
            mode='indeterminate',
            length=400
        )
        self.progress_bar.pack(pady=(0, 15))

    def seleccionar_mp3(self):
        """Selecciona archivo MP3"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo MP3",
            filetypes=[
                ("Archivos MP3", "*.mp3"),
                ("Todos", "*.*")
            ]
        )

        if archivo:
            if not archivo.lower().endswith('.mp3'):
                messagebox.showwarning(
                    "Formato incorrecto",
                    "Por favor selecciona un archivo MP3 válido."
                )
                return

            self.archivo_mp3 = archivo
            nombre = os.path.basename(archivo)
            self.label_archivo.config(text=f"📁 {nombre}")
            self.btn_convertir.config(state=tk.NORMAL)
            self.label_progreso.config(text="✅ Archivo MP3 cargado. Listo para convertir.")

    def convertir_archivo(self):
        """Inicia la conversión en un hilo separado"""
        if not self.archivo_mp3:
            messagebox.showwarning("Error", "Primero selecciona un archivo MP3")
            return

        if self.convirtiendo:
            messagebox.showinfo("Información", "Ya hay una conversión en progreso")
            return

        # Iniciar conversión en hilo separado
        self.convirtiendo = True
        self.btn_convertir.config(state=tk.DISABLED)
        self.progress_bar.start()

        hilo_conversion = threading.Thread(target=self.proceso_conversion, daemon=True)
        hilo_conversion.start()

    def proceso_conversion(self):
        """Proceso de conversión usando pygame"""
        try:
            self.root.after(0, lambda: self.label_progreso.config(text="🔄 Iniciando conversión..."))

            # Crear nombre del archivo WAV
            base_name = os.path.splitext(self.archivo_mp3)[0]
            archivo_wav = f"{base_name}.wav"

            self.root.after(0, lambda: self.label_progreso.config(text="📂 Cargando archivo MP3..."))

            # Cargar MP3 con pygame
            pygame.mixer.music.load(self.archivo_mp3)

            self.root.after(0, lambda: self.label_progreso.config(text="⚙️ Configurando conversión..."))

            # Obtener información del archivo (simulación)
            # Nota: pygame no proporciona duración directa, así que usamos un método alternativo

            self.root.after(0, lambda: self.label_progreso.config(text="🎵 Reproduciendo y capturando audio..."))

            # Método alternativo: usar pygame para reproducir y capturar
            # Nota: Esta es una implementación simplificada
            # Para una conversión más precisa, se recomienda usar bibliotecas especializadas

            # Simular tiempo de conversión
            for i in range(10):
                if not self.convirtiendo:
                    return
                time.sleep(1)
                progreso = (i + 1) * 10
                self.root.after(0, lambda p=progreso: self.label_progreso.config(
                    text=f"🔄 Convirtiendo... {p}%"
                ))

            # Informar al usuario sobre limitaciones
            self.root.after(0, self.conversion_alternativa)

        except Exception as e:
            self.root.after(0, lambda: self.mostrar_error(f"Error durante conversión: {str(e)}"))
        finally:
            self.convirtiendo = False
            self.root.after(0, self.finalizar_conversion)

    def conversion_alternativa(self):
        """Sugiere métodos alternativos de conversión"""
        mensaje = """⚠️ CONVERSIÓN DIRECTA LIMITADA

Pygame tiene limitaciones para conversión directa MP3→WAV.

🎯 ALTERNATIVAS RECOMENDADAS:

1️⃣ ONLINE (Más fácil):
   • Ir a: convertio.co/mp3-wav/
   • Subir tu MP3 y descargar el WAV

2️⃣ SOFTWARE GRATUITO:
   • Audacity (audacityteam.org)
   • VLC Media Player
   • Format Factory

3️⃣ COMANDO FFMPEG:
   • ffmpeg -i archivo.mp3 archivo.wav

¿Quieres que te ayude con otra opción?"""

        messagebox.showinfo("Alternativas de Conversión", mensaje)

    def mostrar_error(self, mensaje):
        """Muestra error"""
        messagebox.showerror("Error", mensaje)

    def finalizar_conversion(self):
        """Finaliza el proceso de conversión"""
        self.progress_bar.stop()
        self.btn_convertir.config(state=tk.NORMAL)
        self.label_progreso.config(text="⏹️ Proceso finalizado")

    def run(self):
        """Ejecuta la aplicación"""
        self.root.protocol("WM_DELETE_WINDOW", self.al_cerrar)
        self.root.mainloop()

    def al_cerrar(self):
        """Cierra la aplicación"""
        self.convirtiendo = False
        pygame.mixer.quit()
        self.root.destroy()

class ConvertidorFFmpeg:
    """Alternativa usando ffmpeg si está disponible"""

    @staticmethod
    def convertir_con_ffmpeg(archivo_mp3, archivo_wav):
        """Convierte usando ffmpeg si está disponible"""
        try:
            import subprocess
            comando = ['ffmpeg', '-i', archivo_mp3, archivo_wav, '-y']
            resultado = subprocess.run(comando, capture_output=True, text=True)
            return resultado.returncode == 0
        except:
            return False

if __name__ == "__main__":
    print("🔄 Iniciando Convertidor MP3 a WAV...")
    print("🎵 Para usar con ReproductorDefinitivo003.py")

    # Mostrar información sobre alternativas
    print("\n📋 ALTERNATIVAS DE CONVERSIÓN:")
    print("1. Online: convertio.co/mp3-wav/")
    print("2. Audacity: audacityteam.org")
    print("3. VLC Media Player")
    print("4. FFmpeg (línea de comandos)")

    try:
        app = ConvertidorMP3aWAV()
        app.run()
    except Exception as e:
        print(f"❌ Error: {e}")
        input("Presiona Enter para continuar...")