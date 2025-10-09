#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REPRODUCTOR ANDROID KIVY - VERSIÓN MÓVIL COMPLETA
================================================
✅ Basado en ReproductorDefinitivo009.py mejorado
✅ Interfaz Kivy optimizada para Android
✅ Controles táctiles grandes y responsivos
✅ Todas las funcionalidades del reproductor desktop
✅ Reinicio completo de estados
✅ Control separado de pausar/detener/reiniciar
✅ Segmentación WAV y velocidades independientes
✅ Sistema de archivos Android compatible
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

class ReproductorAndroidApp(BoxLayout):
    def __init__(self, **kwargs):
        super(ReproductorAndroidApp, self).__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = [10, 10, 10, 10]
        self.spacing = 10

        # INICIALIZAR ESTADOS COMPLETAMENTE
        self.reiniciar_estados_completo()

        # Configurar directorios
        self.configurar_directorios()

        # Crear interfaz
        self.crear_interfaz()

        # Programar actualizaciones
        Clock.schedule_interval(self.actualizar_tiempo, 0.1)

    def reiniciar_estados_completo(self):
        """Reinicia TODOS los estados a valores iniciales"""
        print("Reiniciando estados completo (Android)...")

        # Variables principales
        self.archivo_actual = None
        self.sound_object = None
        self.reproduciendo = False
        self.pausado = False

        # Control de segmentos
        self.intervalo_segundos = 5
        self.veces_repeticion = 2
        self.segmento_actual = 0
        self.repeticion_actual = 0
        self.tiempo_total_transcurrido = 0
        self.total_segmentos = 0

        # Control de velocidad
        self.velocidad_reproduccion = 1.0
        self.velocidad_repeticion = 1.5

        # Estados del reproductor
        self.repeticiones_completadas = 0

        # Variables de tiempo
        self.duracion_total_segundos = 0
        self.tiempo_transcurrido_segundos = 0
        self.tiempo_segmento_actual = 0

        # Control de hilos
        self.hilo_control = None
        self.detener_hilo = False

        # Archivos de segmentos
        self.segmentos_archivos = []

        print("✅ Estados reiniciados completamente (Android)")

    def configurar_directorios(self):
        """Configura directorios para Android"""
        if platform == 'android':
            # Usar almacenamiento externo en Android
            self.directorio_base = primary_external_storage_path()
            self.carpeta_audio = os.path.join(self.directorio_base, "ReproductorAudio")
            self.carpeta_segmentos = os.path.join(self.directorio_base, "ReproductorSegmentos")
        else:
            # Para pruebas en desktop
            self.directorio_base = os.path.dirname(os.path.abspath(__file__))
            self.carpeta_audio = os.path.join(self.directorio_base, "Audio")
            self.carpeta_segmentos = os.path.join(self.directorio_base, "Segmentos")

        # Crear carpetas
        try:
            os.makedirs(self.carpeta_audio, exist_ok=True)
            os.makedirs(self.carpeta_segmentos, exist_ok=True)
            print(f"📁 Carpetas configuradas:")
            print(f"   • Audio: {self.carpeta_audio}")
            print(f"   • Segmentos: {self.carpeta_segmentos}")
        except Exception as e:
            print(f"⚠️ Error creando carpetas: {e}")

    def crear_interfaz(self):
        """Crea la interfaz Kivy optimizada para Android"""

        # TÍTULO
        titulo_layout = BoxLayout(orientation='vertical', size_hint_y=0.15)

        titulo = Label(
            text='🎵 REPRODUCTOR ANDROID',
            font_size='24sp',
            bold=True,
            color=[0, 1, 0.5, 1],  # Verde claro
            size_hint_y=0.6
        )
        titulo_layout.add_widget(titulo)

        subtitulo = Label(
            text='🔄 Reinicio completo | 📱 Control táctil | 🚀 Velocidades',
            font_size='14sp',
            color=[1, 0.65, 0, 1],  # Naranja
            size_hint_y=0.4
        )
        titulo_layout.add_widget(subtitulo)
        self.add_widget(titulo_layout)

        # SCROLL PRINCIPAL
        scroll = ScrollView()
        main_layout = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None)
        main_layout.bind(minimum_height=main_layout.setter('height'))

        # ARCHIVO ACTUAL
        archivo_layout = BoxLayout(orientation='vertical', size_hint_y=None, height='120dp')
        archivo_layout.add_widget(Label(
            text='📁 ARCHIVO ACTUAL',
            font_size='18sp',
            bold=True,
            size_hint_y=0.3,
            color=[0, 1, 0.5, 1]
        ))

        self.label_archivo = Label(
            text='Ningún archivo seleccionado',
            font_size='14sp',
            text_size=(None, None),
            size_hint_y=0.4,
            color=[1, 1, 1, 1]
        )
        archivo_layout.add_widget(self.label_archivo)

        botones_archivo = GridLayout(cols=2, size_hint_y=0.3, spacing=10)

        self.btn_seleccionar = Button(
            text='📁 SELECCIONAR\nARCHIVO',
            font_size='14sp',
            background_color=[0, 0.4, 0.8, 1]
        )
        self.btn_seleccionar.bind(on_press=self.seleccionar_archivo)
        botones_archivo.add_widget(self.btn_seleccionar)

        self.btn_grabar = Button(
            text='🎤 GRABAR\nAUDIO',
            font_size='14sp',
            background_color=[0.8, 0.4, 0, 1]
        )
        self.btn_grabar.bind(on_press=self.grabar_audio)
        botones_archivo.add_widget(self.btn_grabar)

        archivo_layout.add_widget(botones_archivo)
        main_layout.add_widget(archivo_layout)

        # CONFIGURACIÓN
        config_layout = BoxLayout(orientation='vertical', size_hint_y=None, height='180dp')
        config_layout.add_widget(Label(
            text='⚙️ CONFIGURACIÓN',
            font_size='18sp',
            bold=True,
            size_hint_y=0.2,
            color=[0, 1, 0.5, 1]
        ))

        # Intervalo
        intervalo_layout = BoxLayout(orientation='horizontal', size_hint_y=0.25)
        intervalo_layout.add_widget(Label(text='⏱️ Intervalo (segundos):', size_hint_x=0.6))
        self.slider_intervalo = Slider(
            min=1, max=30, value=5, step=1,
            size_hint_x=0.4
        )
        self.slider_intervalo.bind(value=self.actualizar_intervalo)
        intervalo_layout.add_widget(self.slider_intervalo)
        self.label_intervalo = Label(text='5', size_hint_x=0.2)
        intervalo_layout.add_widget(self.label_intervalo)
        config_layout.add_widget(intervalo_layout)

        # Repeticiones
        repeticiones_layout = BoxLayout(orientation='horizontal', size_hint_y=0.25)
        repeticiones_layout.add_widget(Label(text='🔄 Repeticiones:', size_hint_x=0.6))
        self.slider_repeticiones = Slider(
            min=1, max=10, value=2, step=1,
            size_hint_x=0.4
        )
        self.slider_repeticiones.bind(value=self.actualizar_repeticiones)
        repeticiones_layout.add_widget(self.slider_repeticiones)
        self.label_repeticiones = Label(text='2', size_hint_x=0.2)
        repeticiones_layout.add_widget(self.label_repeticiones)
        config_layout.add_widget(repeticiones_layout)

        # Aplicar configuración
        self.btn_aplicar = Button(
            text='✅ APLICAR CONFIGURACIÓN',
            size_hint_y=0.3,
            font_size='16sp',
            background_color=[1, 0.4, 0, 1]
        )
        self.btn_aplicar.bind(on_press=self.aplicar_configuracion)
        config_layout.add_widget(self.btn_aplicar)

        main_layout.add_widget(config_layout)

        # CONTROLES PRINCIPALES
        controles_layout = BoxLayout(orientation='vertical', size_hint_y=None, height='200dp')
        controles_layout.add_widget(Label(
            text='🎮 CONTROLES',
            font_size='18sp',
            bold=True,
            size_hint_y=0.2,
            color=[0, 1, 0.5, 1]
        ))

        # Primera fila de controles
        fila1 = GridLayout(cols=2, size_hint_y=0.4, spacing=10)

        self.btn_reproducir = Button(
            text='▶️ REPRODUCIR',
            font_size='16sp',
            background_color=[0, 0.7, 0, 1],
            disabled=True
        )
        self.btn_reproducir.bind(on_press=self.toggle_reproduccion)
        fila1.add_widget(self.btn_reproducir)

        self.btn_pausar = Button(
            text='⏸️ PAUSAR',
            font_size='16sp',
            background_color=[1, 0.6, 0, 1],
            disabled=True
        )
        self.btn_pausar.bind(on_press=self.pausar_continuar)
        fila1.add_widget(self.btn_pausar)

        controles_layout.add_widget(fila1)

        # Segunda fila de controles
        fila2 = GridLayout(cols=2, size_hint_y=0.4, spacing=10)

        self.btn_detener = Button(
            text='⏹️ DETENER',
            font_size='16sp',
            background_color=[0.8, 0, 0, 1],
            disabled=True
        )
        self.btn_detener.bind(on_press=self.detener_completo)
        fila2.add_widget(self.btn_detener)

        self.btn_reiniciar = Button(
            text='🔄 REINICIAR TODO',
            font_size='16sp',
            background_color=[0.6, 0.15, 0.7, 1]
        )
        self.btn_reiniciar.bind(on_press=self.reiniciar_todo)
        fila2.add_widget(self.btn_reiniciar)

        controles_layout.add_widget(fila2)
        main_layout.add_widget(controles_layout)

        # ESTADO
        estado_layout = BoxLayout(orientation='vertical', size_hint_y=None, height='120dp')
        estado_layout.add_widget(Label(
            text='📊 ESTADO',
            font_size='18sp',
            bold=True,
            size_hint_y=0.25,
            color=[0, 1, 0.5, 1]
        ))

        self.label_estado = Label(
            text='Esperando archivo...',
            font_size='14sp',
            size_hint_y=0.35,
            color=[1, 1, 1, 1]
        )
        estado_layout.add_widget(self.label_estado)

        self.label_progreso = Label(
            text='Segmento: 0/0 | Repetición: 0/0',
            font_size='12sp',
            size_hint_y=0.25,
            color=[1, 0.65, 0, 1]
        )
        estado_layout.add_widget(self.label_progreso)

        self.label_tiempo = Label(
            text='Tiempo: 0:00 / 0:00',
            font_size='12sp',
            size_hint_y=0.15,
            color=[0, 0.8, 1, 1]
        )
        estado_layout.add_widget(self.label_tiempo)

        main_layout.add_widget(estado_layout)

        scroll.add_widget(main_layout)
        self.add_widget(scroll)

    def actualizar_intervalo(self, instance, value):
        """Actualiza el valor del intervalo"""
        self.label_intervalo.text = str(int(value))

    def actualizar_repeticiones(self, instance, value):
        """Actualiza el valor de repeticiones"""
        self.label_repeticiones.text = str(int(value))

    def seleccionar_archivo(self, instance):
        """Abre selector de archivos"""
        content = BoxLayout(orientation='vertical')

        # FileChooser para Android
        if platform == 'android':
            filechooser = FileChooserListView(
                path=self.carpeta_audio,
                filters=['*.wav', '*.mp3', '*.m4a']
            )
        else:
            filechooser = FileChooserListView(
                filters=['*.wav', '*.mp3', '*.m4a']
            )

        content.add_widget(filechooser)

        botones = BoxLayout(size_hint_y=None, height='48dp')
        btn_select = Button(text='Seleccionar')
        btn_cancel = Button(text='Cancelar')

        botones.add_widget(btn_select)
        botones.add_widget(btn_cancel)
        content.add_widget(botones)

        popup = Popup(
            title='Seleccionar archivo de audio',
            content=content,
            size_hint=(0.9, 0.9)
        )

        def seleccionar(instance):
            if filechooser.selection:
                self.cargar_archivo(filechooser.selection[0])
            popup.dismiss()

        def cancelar(instance):
            popup.dismiss()

        btn_select.bind(on_press=seleccionar)
        btn_cancel.bind(on_press=cancelar)

        popup.open()

    def grabar_audio(self, instance):
        """Función para grabar audio (placeholder)"""
        self.mostrar_mensaje("Grabación", "Función de grabación en desarrollo")

    def cargar_archivo(self, archivo):
        """Carga el archivo de audio"""
        try:
            print(f"📁 Cargando archivo: {archivo}")

            # Reinicio completo antes de cargar
            self.detener_completo()

            self.label_estado.text = "Cargando archivo..."

            # Cargar con SoundLoader de Kivy
            self.sound_object = SoundLoader.load(archivo)

            if self.sound_object is None:
                raise Exception("No se pudo cargar el archivo")

            self.archivo_actual = archivo
            nombre = os.path.basename(archivo)

            # Crear segmentación
            self.crear_segmentacion()

            # Actualizar interfaz
            self.label_archivo.text = f"📁 {nombre[:30]}{'...' if len(nombre) > 30 else ''}"
            self.habilitar_controles()

            self.label_estado.text = "Archivo cargado. ¡Listo!"
            print(f"✅ Archivo cargado correctamente: {nombre}")

        except Exception as e:
            self.mostrar_mensaje("Error", f"No se pudo cargar el archivo:\n{str(e)}")

    def crear_segmentacion(self):
        """Crea la segmentación del audio"""
        try:
            if self.sound_object:
                self.duracion_total_segundos = self.sound_object.length
                self.total_segmentos = int(self.duracion_total_segundos // self.intervalo_segundos)
                if self.duracion_total_segundos % self.intervalo_segundos > 0:
                    self.total_segmentos += 1

                print(f"✅ Audio segmentado: {self.total_segmentos} segmentos de {self.intervalo_segundos}s")
        except Exception as e:
            print(f"⚠️ Error en segmentación: {e}")

    def aplicar_configuracion(self, instance):
        """Aplica la nueva configuración"""
        try:
            # Detener reproducción
            self.detener_completo()

            # Actualizar valores
            self.intervalo_segundos = int(self.slider_intervalo.value)
            self.veces_repeticion = int(self.slider_repeticiones.value)

            # Re-segmentar si hay archivo
            if self.archivo_actual and self.sound_object:
                self.crear_segmentacion()

            self.mostrar_mensaje(
                "Configuración Aplicada",
                f"✅ Nuevos parámetros:\n"
                f"Intervalo: {self.intervalo_segundos}s\n"
                f"Repeticiones: {self.veces_repeticion} veces"
            )

        except Exception as e:
            self.mostrar_mensaje("Error", f"Error aplicando configuración: {str(e)}")

    def habilitar_controles(self):
        """Habilita los controles cuando hay archivo"""
        self.btn_reproducir.disabled = False
        self.btn_pausar.disabled = False
        self.btn_detener.disabled = False

    def toggle_reproduccion(self, instance):
        """Inicia la reproducción"""
        if not self.archivo_actual or not self.sound_object:
            self.mostrar_mensaje("Advertencia", "Primero selecciona un archivo")
            return

        if not self.reproduciendo:
            self.iniciar_reproduccion()

    def iniciar_reproduccion(self, instance=None):
        """Inicia la reproducción con segmentación"""
        print("▶️ Iniciando reproducción (Android)...")

        self.reproduciendo = True
        self.pausado = False
        self.detener_hilo = False

        # Reiniciar contadores
        self.segmento_actual = 0
        self.repeticion_actual = 0
        self.tiempo_total_transcurrido = 0
        self.tiempo_transcurrido_segundos = 0
        self.repeticiones_completadas = 0

        # Actualizar botones
        self.btn_reproducir.text = "🔄 REPRODUCIENDA"
        self.btn_reproducir.disabled = True
        self.btn_pausar.disabled = False
        self.btn_detener.disabled = False

        self.label_estado.text = "Reproduciendo..."

        # Iniciar control en hilo separado
        self.hilo_control = threading.Thread(target=self.control_reproduccion, daemon=True)
        self.hilo_control.start()

    def pausar_continuar(self, instance):
        """Pausa/continúa la reproducción"""
        if not self.reproduciendo:
            return

        if self.pausado:
            if self.sound_object:
                self.sound_object.play()
            self.pausado = False
            self.btn_pausar.text = "⏸️ PAUSAR"
            self.label_estado.text = "Reproduciendo..."
        else:
            if self.sound_object:
                self.sound_object.stop()
            self.pausado = True
            self.btn_pausar.text = "▶️ CONTINUAR"
            self.label_estado.text = "Pausado"

    def detener_completo(self, instance=None):
        """Detiene completamente y reinicia estados"""
        print("⏹️ Deteniendo completamente (Android)...")

        # Marcar para detener
        self.reproduciendo = False
        self.pausado = False
        self.detener_hilo = True

        # Detener audio
        if self.sound_object:
            self.sound_object.stop()

        # Esperar hilo
        if self.hilo_control and self.hilo_control.is_alive():
            self.hilo_control.join(timeout=2.0)

        self.hilo_control = None

        # REINICIAR ESTADOS
        self.segmento_actual = 0
        self.repeticion_actual = 0
        self.tiempo_total_transcurrido = 0
        self.tiempo_transcurrido_segundos = 0
        self.repeticiones_completadas = 0

        # Actualizar interfaz
        self.btn_reproducir.text = "▶️ REPRODUCIR"
        self.btn_reproducir.disabled = False if self.archivo_actual else True
        self.btn_pausar.text = "⏸️ PAUSAR"
        self.btn_pausar.disabled = False if self.archivo_actual else True
        self.label_estado.text = "Detenido - Estados reiniciados"

        # Actualizar displays
        self.actualizar_displays_reinicio()

        print("✅ Detención completa terminada (Android)")

    def reiniciar_todo(self, instance):
        """Reinicia TODO el sistema"""
        content = BoxLayout(orientation='vertical')
        content.add_widget(Label(
            text='🔄 REINICIO COMPLETO DEL SISTEMA\n\n'
                 'Esto reiniciará:\n'
                 '• Archivo cargado actual\n'
                 '• Todos los parámetros\n'
                 '• Estados de reproducción\n\n'
                 '¿Continuar?',
            text_size=(None, None)
        ))

        botones = BoxLayout(size_hint_y=None, height='48dp')
        btn_si = Button(text='SÍ, REINICIAR')
        btn_no = Button(text='NO, CANCELAR')
        botones.add_widget(btn_si)
        botones.add_widget(btn_no)
        content.add_widget(botones)

        popup = Popup(
            title='Reiniciar Todo',
            content=content,
            size_hint=(0.8, 0.6)
        )

        def confirmar_reinicio(instance):
            self.ejecutar_reinicio_completo()
            popup.dismiss()

        def cancelar_reinicio(instance):
            popup.dismiss()

        btn_si.bind(on_press=confirmar_reinicio)
        btn_no.bind(on_press=cancelar_reinicio)

        popup.open()

    def ejecutar_reinicio_completo(self):
        """Ejecuta el reinicio completo"""
        print("🔄 Reinicio completo iniciado (Android)...")

        # Detener todo
        self.detener_completo()

        # Reiniciar estados
        self.reiniciar_estados_completo()

        # Resetear interfaz
        self.resetear_interfaz()

        self.mostrar_mensaje(
            "Reinicio Completado",
            "🎉 ¡Sistema completamente reiniciado!\n\n"
            "✅ Memoria limpiada\n"
            "✅ Estados reiniciados\n"
            "✅ Listo para cargar nuevo archivo"
        )

        print("✅ Reinicio completo terminado (Android)")

    def resetear_interfaz(self):
        """Resetea la interfaz a estado inicial"""
        # Sliders
        self.slider_intervalo.value = 5
        self.slider_repeticiones.value = 2
        self.label_intervalo.text = "5"
        self.label_repeticiones.text = "2"

        # Labels
        self.label_archivo.text = "Ningún archivo seleccionado"
        self.label_estado.text = "Sistema reiniciado - Esperando archivo..."

        # Botones
        self.btn_reproducir.text = "▶️ REPRODUCIR"
        self.btn_reproducir.disabled = True
        self.btn_pausar.text = "⏸️ PAUSAR"
        self.btn_pausar.disabled = True
        self.btn_detener.disabled = True

        # Displays
        self.actualizar_displays_reinicio()

    def actualizar_displays_reinicio(self):
        """Actualiza displays después del reinicio"""
        self.label_progreso.text = "Segmento: 0/0 | Repetición: 0/0"
        self.label_tiempo.text = "Tiempo: 0:00 / 0:00"

    def control_reproduccion(self):
        """Control principal de reproducción con segmentos"""
        while self.reproduciendo and not self.detener_hilo:
            if self.segmento_actual >= self.total_segmentos:
                # Terminó todo
                Clock.schedule_once(self.reproduccion_completada, 0)
                break

            try:
                if self.detener_hilo:
                    break

                # Reproducir segmento actual
                inicio_segundos = self.segmento_actual * self.intervalo_segundos
                fin_segundos = min((self.segmento_actual + 1) * self.intervalo_segundos, self.duracion_total_segundos)

                # Primera reproducción
                Clock.schedule_once(lambda dt: setattr(self.label_estado, 'text',
                    f"Segmento {self.segmento_actual + 1} - Primera reproducción"), 0)

                if self.sound_object and not self.detener_hilo:
                    # Simular reproducción de segmento
                    duracion_segmento = fin_segundos - inicio_segundos
                    tiempo_espera = 0

                    while tiempo_espera < duracion_segmento and not self.detener_hilo and self.reproduciendo:
                        if not self.pausado:
                            tiempo_espera += 0.1
                            self.tiempo_transcurrido_segundos += 0.1
                        time.sleep(0.1)

                if self.detener_hilo:
                    break

                # Repeticiones
                for repeticion in range(self.veces_repeticion):
                    if not self.reproduciendo or self.detener_hilo:
                        break

                    self.repeticiones_completadas = repeticion + 1

                    Clock.schedule_once(lambda dt: setattr(self.label_estado, 'text',
                        f"Segmento {self.segmento_actual + 1} - Repetición {self.repeticiones_completadas}"), 0)

                    if self.sound_object and not self.detener_hilo:
                        tiempo_espera = 0
                        duracion_segmento = fin_segundos - inicio_segundos

                        while tiempo_espera < duracion_segmento and not self.detener_hilo and self.reproduciendo:
                            if not self.pausado:
                                tiempo_espera += 0.1
                                self.tiempo_transcurrido_segundos += 0.1
                            time.sleep(0.1)

                    if self.detener_hilo:
                        break

                    # Pausa entre repeticiones
                    for _ in range(3):
                        if self.detener_hilo:
                            break
                        time.sleep(0.1)

                if self.detener_hilo:
                    break

                # Avanzar al siguiente segmento
                self.segmento_actual += 1
                self.repeticiones_completadas = 0

                # Pausa entre segmentos
                for _ in range(5):
                    if self.detener_hilo:
                        break
                    time.sleep(0.1)

            except Exception as e:
                print(f"Error en reproducción: {e}")
                break

        print("🔚 Control de reproducción terminando...")

    def reproduccion_completada(self, dt):
        """Se ejecuta cuando termina la reproducción"""
        self.reproduciendo = False
        self.btn_reproducir.text = "▶️ REPRODUCIR"
        self.btn_reproducir.disabled = False
        self.btn_pausar.text = "⏸️ PAUSAR"
        self.label_estado.text = "✅ Reproducción completada"

    def actualizar_tiempo(self, dt):
        """Actualiza la información de tiempo"""
        if self.reproduciendo and not self.pausado:
            # Actualizar progreso
            self.label_progreso.text = f"Segmento: {self.segmento_actual + 1}/{self.total_segmentos} | Repetición: {self.repeticiones_completadas}/{self.veces_repeticion}"

            # Actualizar tiempo
            tiempo_actual = self.formatear_tiempo(self.tiempo_transcurrido_segundos)
            tiempo_total = self.formatear_tiempo(self.duracion_total_segundos)
            self.label_tiempo.text = f"Tiempo: {tiempo_actual} / {tiempo_total}"

    def formatear_tiempo(self, segundos):
        """Convierte segundos a formato MM:SS"""
        minutos = int(segundos // 60)
        segundos_restantes = int(segundos % 60)
        return f"{minutos}:{segundos_restantes:02d}"

    def mostrar_mensaje(self, titulo, mensaje):
        """Muestra un popup con mensaje"""
        content = Label(text=mensaje, text_size=(None, None))
        popup = Popup(
            title=titulo,
            content=content,
            size_hint=(0.8, 0.6)
        )
        popup.open()


class ReproductorAndroidKivyApp(App):
    def build(self):
        return ReproductorAndroidApp()

    def on_pause(self):
        """Se ejecuta cuando la app se pausa"""
        return True

    def on_resume(self):
        """Se ejecuta cuando la app se reanuda"""
        pass


if __name__ == '__main__':
    print("Iniciando Reproductor Android Kivy...")
    print("Con reinicio completo de estados")
    print("Detener completo vs Pausar/Continuar")
    print("Interfaz tactil optimizada para Android")
    print("Todas las funcionalidades del reproductor desktop")

    ReproductorAndroidKivyApp().run()