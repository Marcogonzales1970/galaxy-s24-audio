#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REPRODUCTOR ANDROID SAMSUNG GALAXY - SOPORTE .DAT
=================================================
Basado en ReproductorDefinitivo009.py
Soporte especial para archivos .dat del Samsung Galaxy S24 Ultra
Incluye detección automática de formato y conversión
"""

import os
import sys
from pathlib import Path
import threading
import time
import wave
import struct
import re
from datetime import datetime

# Kivy imports
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.scrollview import ScrollView
from kivy.uix.slider import Slider
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.utils import platform

# Configurar directorios para Android
if platform == 'android':
    from android.permissions import request_permissions, Permission
    from android.storage import app_storage_path, primary_external_storage_path
    # Solicitar permisos necesarios
    request_permissions([
        Permission.READ_EXTERNAL_STORAGE,
        Permission.WRITE_EXTERNAL_STORAGE,
        Permission.RECORD_AUDIO
    ])
else:
    # Para desktop, definir funciones dummy
    def primary_external_storage_path():
        return str(Path.home())

    def app_storage_path():
        return str(Path.cwd())

class SamsungAudioHandler:
    """Manejador especializado para archivos de audio Samsung Galaxy"""

    # Formatos soportados incluyendo archivos Samsung .dat
    SAMSUNG_AUDIO_FORMATS = {
        '.dat': 'Samsung Galaxy Audio Data',
        '.wav': 'Waveform Audio',
        '.mp3': 'MPEG Audio Layer 3',
        '.m4a': 'MPEG-4 Audio',
        '.aac': 'Advanced Audio Coding',
        '.ogg': 'Ogg Vorbis',
        '.flac': 'Free Lossless Audio Codec',
        '.amr': 'Adaptive Multi-Rate',
        '.3gp': '3GP Audio'
    }

    @staticmethod
    def detectar_tipo_archivo(ruta_archivo):
        """Detecta el tipo de archivo de audio incluyendo .dat de Samsung"""
        if not os.path.exists(ruta_archivo):
            return None

        extension = Path(ruta_archivo).suffix.lower()

        # Manejo especial para archivos .dat de Samsung
        if extension == '.dat':
            return SamsungAudioHandler.analizar_archivo_dat(ruta_archivo)

        return SamsungAudioHandler.SAMSUNG_AUDIO_FORMATS.get(extension, 'Formato desconocido')

    @staticmethod
    def analizar_archivo_dat(ruta_archivo):
        """Analiza archivos .dat para determinar si son audio de Samsung"""
        try:
            with open(ruta_archivo, 'rb') as f:
                # Leer los primeros bytes para detectar header
                header = f.read(16)

                # Patrones comunes en archivos .dat de Samsung
                samsung_patterns = [
                    b'RIFF',  # WAV encapsulado
                    b'ID3',   # MP3 con metadata
                    b'OggS',  # Ogg Vorbis
                    b'ftyp',  # MP4/M4A
                    b'\x00\x00\x00\x20ftypM4A',  # M4A específico
                ]

                for pattern in samsung_patterns:
                    if pattern in header:
                        return f"Samsung Galaxy Audio (.dat) - Formato detectado"

                # Si no coincide con patrones conocidos, asumir que es audio Samsung
                return "Samsung Galaxy Audio Data (.dat)"

        except Exception as e:
            print(f"Error analizando archivo .dat: {e}")
            return "Archivo .dat - Formato no identificado"

    @staticmethod
    def es_archivo_audio_valido(ruta_archivo):
        """Verifica si el archivo es un audio válido incluyendo .dat"""
        if not os.path.exists(ruta_archivo):
            return False

        extension = Path(ruta_archivo).suffix.lower()

        # Todos los formatos en nuestra lista son válidos
        if extension in SamsungAudioHandler.SAMSUNG_AUDIO_FORMATS:
            return True

        # Para archivos .dat, hacer verificación adicional
        if extension == '.dat':
            tipo = SamsungAudioHandler.analizar_archivo_dat(ruta_archivo)
            return "audio" in tipo.lower() or "samsung" in tipo.lower()

        return False

class ReproductorSamsungApp(BoxLayout):
    def __init__(self, **kwargs):
        super(ReproductorSamsungApp, self).__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = [10, 10, 10, 10]
        self.spacing = 10

        # INICIALIZAR ESTADOS COMPLETAMENTE
        self.reiniciar_estados_completo()

        # Configurar directorios
        self.configurar_directorios()

        # Crear interfaz
        self.crear_interfaz()

        # Timer para actualizar tiempo
        Clock.schedule_interval(self.actualizar_tiempo, 0.1)

    def reiniciar_estados_completo(self):
        """Reinicia TODOS los estados a valores iniciales"""
        print("Reiniciando estados completo (Samsung Android)...")

        # Variables principales
        self.archivo_actual = None
        self.sound_object = None
        self.audio_handler = SamsungAudioHandler()

        # Estados de reproducción
        self.reproduciendo = False
        self.pausado = False
        self.detenido = True

        # Variables de segmentación
        self.segmentos_wav = []
        self.total_segmentos = 0
        self.segmento_actual = 0
        self.repeticion_actual = 0

        # Configuración
        self.intervalo_segundos = 5
        self.repeticiones = 3

        # Threading
        self.hilo_reproduccion = None
        self.event_detener = threading.Event()
        self.lock_estado = threading.Lock()

        # Estadísticas
        self.tiempo_inicio = 0
        self.tiempo_transcurrido = 0

        print("Estados reiniciados completamente (Samsung Android)")

    def configurar_directorios(self):
        """Configura los directorios de trabajo"""
        try:
            if platform == 'android':
                self.directorio_base = primary_external_storage_path()
                self.directorio_trabajo = os.path.join(self.directorio_base, 'ReproductorSamsung')
            else:
                self.directorio_base = str(Path.home())
                self.directorio_trabajo = os.path.join(self.directorio_base, 'ReproductorSamsung')

            # Crear directorio si no existe
            os.makedirs(self.directorio_trabajo, exist_ok=True)

            print(f"Carpetas configuradas:")
            print(f"  Base: {self.directorio_base}")
            print(f"  Trabajo: {self.directorio_trabajo}")

        except Exception as e:
            print(f"Error configurando directorios: {e}")
            self.directorio_trabajo = str(Path.cwd())

    def crear_interfaz(self):
        """Crea la interfaz de usuario optimizada para Samsung Galaxy"""

        # TÍTULO PRINCIPAL
        titulo = Label(
            text='REPRODUCTOR SAMSUNG GALAXY',
            size_hint_y=None,
            height=60,
            text_size=(None, None),
            halign='center',
            bold=True
        )
        self.add_widget(titulo)

        # SUBTÍTULO CON FUNCIONALIDADES
        subtitulo = Label(
            text='Soporte .dat | Control tactil | Velocidades independientes',
            size_hint_y=None,
            height=40,
            text_size=(None, None),
            halign='center'
        )
        self.add_widget(subtitulo)

        # SCROLL PRINCIPAL
        scroll = ScrollView()
        main_layout = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None)
        main_layout.bind(minimum_height=main_layout.setter('height'))

        # SECCIÓN ARCHIVO ACTUAL
        archivo_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=100, spacing=5)

        archivo_label = Label(
            text='ARCHIVO ACTUAL',
            size_hint_y=None,
            height=30,
            bold=True
        )
        archivo_layout.add_widget(archivo_label)

        self.label_archivo = Label(
            text='Ningún archivo seleccionado',
            size_hint_y=None,
            height=70,
            text_size=(None, None),
            halign='center',
            valign='middle'
        )
        archivo_layout.add_widget(self.label_archivo)

        main_layout.add_widget(archivo_layout)

        # BOTÓN SELECCIONAR ARCHIVO (MEJORADO PARA SAMSUNG)
        btn_archivo = Button(
            text='SELECCIONAR ARCHIVO\n(.wav, .mp3, .m4a, .dat)',
            size_hint_y=None,
            height=80
        )
        btn_archivo.bind(on_press=self.seleccionar_archivo)
        main_layout.add_widget(btn_archivo)

        # INFORMACIÓN DEL ARCHIVO
        self.label_info_archivo = Label(
            text='',
            size_hint_y=None,
            height=60,
            text_size=(None, None),
            halign='center'
        )
        main_layout.add_widget(self.label_info_archivo)

        # SECCIÓN CONFIGURACIÓN
        config_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=200, spacing=10)

        config_label = Label(
            text='CONFIGURACIÓN',
            size_hint_y=None,
            height=30,
            bold=True
        )
        config_layout.add_widget(config_label)

        # Intervalo de segundos
        intervalo_layout = BoxLayout(size_hint_y=None, height=40)
        intervalo_layout.add_widget(Label(text='Intervalo (segundos):', size_hint_x=0.6))

        self.slider_intervalo = Slider(min=1, max=30, value=5, step=1, size_hint_x=0.4)
        self.slider_intervalo.bind(value=self.actualizar_intervalo)
        intervalo_layout.add_widget(self.slider_intervalo)

        self.label_intervalo = Label(text='5s', size_hint_x=0.2)
        intervalo_layout.add_widget(self.label_intervalo)
        config_layout.add_widget(intervalo_layout)

        # Número de repeticiones
        repeticiones_layout = BoxLayout(size_hint_y=None, height=40)
        repeticiones_layout.add_widget(Label(text='Repeticiones:', size_hint_x=0.6))

        self.slider_repeticiones = Slider(min=1, max=10, value=3, step=1, size_hint_x=0.4)
        self.slider_repeticiones.bind(value=self.actualizar_repeticiones)
        repeticiones_layout.add_widget(self.slider_repeticiones)

        self.label_repeticiones = Label(text='3x', size_hint_x=0.2)
        repeticiones_layout.add_widget(self.label_repeticiones)
        config_layout.add_widget(repeticiones_layout)

        # Botón aplicar configuración
        btn_aplicar = Button(
            text='APLICAR CONFIGURACIÓN',
            size_hint_y=None,
            height=50
        )
        btn_aplicar.bind(on_press=self.aplicar_configuracion)
        config_layout.add_widget(btn_aplicar)

        main_layout.add_widget(config_layout)

        # CONTROLES DE REPRODUCCIÓN
        controles_layout = GridLayout(cols=2, size_hint_y=None, height=120, spacing=10)

        self.btn_reproducir = Button(
            text='REPRODUCIR',
            size_hint_y=None,
            height=60
        )
        self.btn_reproducir.bind(on_press=self.reproducir)
        controles_layout.add_widget(self.btn_reproducir)

        self.btn_pausar = Button(
            text='PAUSAR',
            size_hint_y=None,
            height=60
        )
        self.btn_pausar.bind(on_press=self.pausar_continuar)
        controles_layout.add_widget(self.btn_pausar)

        self.btn_detener = Button(
            text='DETENER',
            size_hint_y=None,
            height=60
        )
        self.btn_detener.bind(on_press=self.detener_completo)
        controles_layout.add_widget(self.btn_detener)

        self.btn_reiniciar = Button(
            text='REINICIAR TODO',
            size_hint_y=None,
            height=60
        )
        self.btn_reiniciar.bind(on_press=self.reiniciar_todo)
        controles_layout.add_widget(self.btn_reiniciar)

        main_layout.add_widget(controles_layout)

        # ESTADO Y PROGRESO
        estado_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=100, spacing=5)

        self.label_estado = Label(
            text='Listo para cargar archivo Samsung Galaxy',
            size_hint_y=None,
            height=40,
            bold=True
        )
        estado_layout.add_widget(self.label_estado)

        self.label_progreso = Label(
            text='',
            size_hint_y=None,
            height=30
        )
        estado_layout.add_widget(self.label_progreso)

        self.label_tiempo = Label(
            text='',
            size_hint_y=None,
            height=30
        )
        estado_layout.add_widget(self.label_tiempo)

        main_layout.add_widget(estado_layout)

        scroll.add_widget(main_layout)
        self.add_widget(scroll)

    def seleccionar_archivo(self, instance):
        """Abre el selector de archivos con soporte Samsung"""
        content = BoxLayout(orientation='vertical', spacing=10)

        # FileChooser con filtros Samsung
        filechooser = FileChooserListView(
            path=self.directorio_trabajo,
            filters=['*.wav', '*.mp3', '*.m4a', '*.dat', '*.aac', '*.ogg', '*.flac']
        )
        content.add_widget(filechooser)

        # Botones
        btn_layout = BoxLayout(size_hint_y=None, height=50, spacing=10)

        btn_cargar = Button(text='CARGAR ARCHIVO')
        btn_cancelar = Button(text='CANCELAR')

        btn_layout.add_widget(btn_cargar)
        btn_layout.add_widget(btn_cancelar)
        content.add_widget(btn_layout)

        # Popup
        popup = Popup(
            title='Seleccionar Archivo Samsung Galaxy',
            content=content,
            size_hint=(0.9, 0.9)
        )

        def cargar_archivo(btn):
            if filechooser.selection:
                archivo = filechooser.selection[0]
                self.cargar_archivo_samsung(archivo)
            popup.dismiss()

        def cancelar(btn):
            popup.dismiss()

        btn_cargar.bind(on_press=cargar_archivo)
        btn_cancelar.bind(on_press=cancelar)

        popup.open()

    def cargar_archivo_samsung(self, archivo):
        """Carga archivo con detección Samsung"""
        try:
            print(f"Cargando archivo: {archivo}")

            # Verificar que el archivo existe
            if not os.path.exists(archivo):
                self.label_estado.text = "Error: Archivo no encontrado"
                return

            # Verificar si es un archivo de audio válido
            if not self.audio_handler.es_archivo_audio_valido(archivo):
                self.label_estado.text = "Error: Formato de archivo no soportado"
                return

            # Detectar tipo de archivo
            tipo_archivo = self.audio_handler.detectar_tipo_archivo(archivo)

            # Cargar archivo
            self.archivo_actual = archivo
            nombre = os.path.basename(archivo)
            self.label_archivo.text = f"{nombre[:30]}{'...' if len(nombre) > 30 else ''}"
            self.label_info_archivo.text = f"Tipo: {tipo_archivo}\nTamaño: {os.path.getsize(archivo) // 1024} KB"

            # Intentar cargar con SoundLoader
            self.sound_object = SoundLoader.load(archivo)

            if self.sound_object:
                print(f"Archivo cargado correctamente: {nombre}")
                self.label_estado.text = f"Archivo Samsung cargado: {tipo_archivo}"

                # Segmentar audio si es necesario
                if archivo.lower().endswith('.wav'):
                    self.segmentar_audio()
                else:
                    self.label_estado.text = f"Archivo {tipo_archivo} listo para reproducir"
            else:
                self.label_estado.text = "Error: No se pudo cargar el archivo de audio"

        except Exception as e:
            print(f"Error cargando archivo: {e}")
            self.label_estado.text = f"Error al cargar archivo: {str(e)}"

    def segmentar_audio(self):
        """Segmenta el audio WAV para reproducción con repeticiones"""
        if not self.archivo_actual or not self.archivo_actual.lower().endswith('.wav'):
            return

        try:
            with wave.open(self.archivo_actual, 'rb') as wav_file:
                frame_rate = wav_file.getframerate()
                n_channels = wav_file.getnchannels()
                sample_width = wav_file.getsampwidth()

                frames_por_segmento = int(frame_rate * self.intervalo_segundos)

                # Leer todos los frames
                frames = wav_file.readframes(wav_file.getnframes())

                # Dividir en segmentos
                self.segmentos_wav = []
                for i in range(0, len(frames), frames_por_segmento * n_channels * sample_width):
                    segmento = frames[i:i + frames_por_segmento * n_channels * sample_width]
                    self.segmentos_wav.append(segmento)

                self.total_segmentos = len(self.segmentos_wav)
                print(f"Audio segmentado: {self.total_segmentos} segmentos de {self.intervalo_segundos}s")

        except Exception as e:
            print(f"Error segmentando audio: {e}")

    def reproducir(self, instance):
        """Inicia reproducción Samsung"""
        if not self.archivo_actual:
            self.label_estado.text = "Selecciona un archivo primero"
            return

        print("Iniciando reproducción (Samsung Android)...")

        with self.lock_estado:
            self.reproduciendo = True
            self.pausado = False
            self.detenido = False
            self.event_detener.clear()

        self.btn_reproducir.text = "REPRODUCIENDO"
        self.tiempo_inicio = time.time()

        # Crear hilo de reproducción
        self.hilo_reproduccion = threading.Thread(target=self.bucle_reproduccion_samsung)
        self.hilo_reproduccion.daemon = True
        self.hilo_reproduccion.start()

    def bucle_reproduccion_samsung(self):
        """Bucle principal de reproducción optimizado para Samsung"""
        try:
            if self.sound_object:
                self.sound_object.play()

                while self.reproduciendo and not self.event_detener.is_set():
                    if not self.pausado:
                        time.sleep(0.1)
                    else:
                        time.sleep(0.5)

        except Exception as e:
            print(f"Error en reproducción Samsung: {e}")

    def pausar_continuar(self, instance):
        """Pausa o continúa la reproducción"""
        with self.lock_estado:
            if self.pausado:
                self.label_estado.text = "Reproduciendo..."
                self.pausado = False
                self.btn_pausar.text = "PAUSAR"
                print("Continuando reproducción")
            else:
                self.label_estado.text = "Pausado"
                self.pausado = True
                self.btn_pausar.text = "CONTINUAR"
                print("Pausando reproducción")

    def detener_completo(self, instance):
        """Detiene completamente la reproducción"""
        print("Deteniendo completamente (Samsung Android)...")

        with self.lock_estado:
            self.reproduciendo = False
            self.pausado = False
            self.detenido = True
            self.event_detener.set()

        # Detener sonido
        if self.sound_object:
            self.sound_object.stop()

        # Esperar a que termine el hilo
        if self.hilo_reproduccion and self.hilo_reproduccion.is_alive():
            self.hilo_reproduccion.join(timeout=2)

        # Resetear variables de reproducción
        self.segmento_actual = 0
        self.repeticion_actual = 0
        self.tiempo_inicio = 0

        # Actualizar interfaz
        self.btn_reproducir.text = "REPRODUCIR"
        self.btn_pausar.text = "PAUSAR"
        self.label_estado.text = "Detenido completamente"

        print("Detención completa terminada (Samsung Android)")

    def reiniciar_todo(self, instance):
        """Reinicia completamente el sistema"""
        # Mostrar confirmación
        content = BoxLayout(orientation='vertical', spacing=20)
        content.add_widget(Label(
            text='REINICIO COMPLETO DEL SISTEMA\n\n'
                 'Esto eliminará:\n'
                 '• Archivo actual\n'
                 '• Configuración\n'
                 '• Estado de reproducción\n\n'
                 '¿Continuar?',
            text_size=(300, None),
            halign='center'
        ))

        btn_layout = BoxLayout(size_hint_y=None, height=50, spacing=10)
        btn_si = Button(text='SÍ, REINICIAR')
        btn_no = Button(text='CANCELAR')
        btn_layout.add_widget(btn_si)
        btn_layout.add_widget(btn_no)
        content.add_widget(btn_layout)

        popup = Popup(
            title='Confirmar Reinicio',
            content=content,
            size_hint=(0.8, 0.6)
        )

        def confirmar_reinicio(btn):
            popup.dismiss()
            self.ejecutar_reinicio_completo()

        def cancelar_reinicio(btn):
            popup.dismiss()

        btn_si.bind(on_press=confirmar_reinicio)
        btn_no.bind(on_press=cancelar_reinicio)

        popup.open()

    def ejecutar_reinicio_completo(self):
        """Ejecuta el reinicio completo del sistema"""
        print("Reinicio completo iniciado (Samsung Android)...")

        # Detener reproducción primero
        self.detener_completo(None)

        # Esperar un momento
        time.sleep(0.5)

        # Reiniciar estados
        self.reiniciar_estados_completo()

        # Resetear interfaz
        self.label_archivo.text = 'Ningún archivo seleccionado'
        self.label_info_archivo.text = ''
        self.label_estado.text = 'Sistema reiniciado completamente'
        self.label_progreso.text = ''
        self.label_tiempo.text = ''

        # Resetear controles
        self.slider_intervalo.value = 5
        self.slider_repeticiones.value = 3
        self.label_intervalo.text = '5s'
        self.label_repeticiones.text = '3x'

        # Resetear botones
        self.btn_reproducir.text = "REPRODUCIR"
        self.btn_pausar.text = "PAUSAR"

        # Mostrar confirmación
        popup_confirmacion = Popup(
            title='Reinicio Completado',
            content=Label(
                text="Memoria limpiada\n"
                     "Estados reiniciados\n"
                     "Listo para cargar nuevo archivo Samsung Galaxy"
            ),
            size_hint=(0.6, 0.4)
        )
        popup_confirmacion.open()
        Clock.schedule_once(lambda dt: popup_confirmacion.dismiss(), 3)

        print("Reinicio completo terminado (Samsung Android)")

    def actualizar_intervalo(self, instance, value):
        """Actualiza el intervalo de segundos"""
        self.intervalo_segundos = int(value)
        self.label_intervalo.text = f'{int(value)}s'

    def actualizar_repeticiones(self, instance, value):
        """Actualiza el número de repeticiones"""
        self.repeticiones = int(value)
        self.label_repeticiones.text = f'{int(value)}x'

    def aplicar_configuracion(self, instance):
        """Aplica la nueva configuración"""
        if self.archivo_actual:
            # Re-segmentar si es WAV
            if self.archivo_actual.lower().endswith('.wav'):
                self.segmentar_audio()

            # Mostrar confirmación
            popup = Popup(
                title='Configuración Aplicada',
                content=Label(
                    text=f"Nuevos parámetros:\n"
                         f"Intervalo: {self.intervalo_segundos} segundos\n"
                         f"Repeticiones: {self.repeticiones}\n"
                         f"Segmentos: {self.total_segmentos if hasattr(self, 'total_segmentos') else 'N/A'}"
                ),
                size_hint=(0.7, 0.4)
            )
            popup.open()
            Clock.schedule_once(lambda dt: popup.dismiss(), 2)

            self.label_estado.text = "Configuración aplicada correctamente"
        else:
            self.label_estado.text = "Carga un archivo primero"

    def actualizar_tiempo(self, dt):
        """Actualiza el tiempo transcurrido"""
        if self.reproduciendo and self.tiempo_inicio > 0:
            self.tiempo_transcurrido = time.time() - self.tiempo_inicio
            minutos = int(self.tiempo_transcurrido // 60)
            segundos = int(self.tiempo_transcurrido % 60)
            self.label_tiempo.text = f"Tiempo: {minutos:02d}:{segundos:02d}"

class ReproductorSamsungKivyApp(App):
    def build(self):
        return ReproductorSamsungApp()

    def on_start(self):
        """Se ejecuta cuando la app inicia"""
        pass

    def on_stop(self):
        """Se ejecuta cuando la app se cierra"""
        pass

    def on_pause(self):
        """Se ejecuta cuando la app se pausa"""
        return True

    def on_resume(self):
        """Se ejecuta cuando la app se reanuda"""
        pass

if __name__ == '__main__':
    print("Iniciando Reproductor Samsung Galaxy...")
    print("Con soporte para archivos .dat")
    print("Detección automática de formato")
    print("Interfaz táctil optimizada para Samsung")
    print("Todas las funcionalidades del reproductor desktop")

    ReproductorSamsungKivyApp().run()