#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REPRODUCTOR ANDROID KIVY - VERSIÓN MÓVIL SIMPLE
================================================
Basado en ReproductorDefinitivo009.py
Versión simplificada sin emojis para pruebas
"""

import os
import sys
from pathlib import Path
import threading
import time
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.utils import platform

class ReproductorSimpleApp(BoxLayout):
    def __init__(self, **kwargs):
        super(ReproductorSimpleApp, self).__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = [10, 10, 10, 10]
        self.spacing = 10

        # Estados
        self.archivo_actual = None
        self.sound_object = None
        self.reproduciendo = False
        self.pausado = False

        self.crear_interfaz()

    def crear_interfaz(self):
        # Título
        titulo = Label(
            text='REPRODUCTOR ANDROID SIMPLE',
            size_hint_y=None,
            height=60,
            text_size=(None, None),
            halign='center'
        )
        self.add_widget(titulo)

        # Label de estado
        self.label_estado = Label(
            text='Listo para cargar archivo',
            size_hint_y=None,
            height=40
        )
        self.add_widget(self.label_estado)

        # Botón seleccionar archivo
        btn_archivo = Button(
            text='SELECCIONAR ARCHIVO',
            size_hint_y=None,
            height=60
        )
        btn_archivo.bind(on_press=self.seleccionar_archivo)
        self.add_widget(btn_archivo)

        # Botón reproducir
        self.btn_reproducir = Button(
            text='REPRODUCIR',
            size_hint_y=None,
            height=60
        )
        self.btn_reproducir.bind(on_press=self.reproducir)
        self.add_widget(self.btn_reproducir)

        # Botón pausar
        self.btn_pausar = Button(
            text='PAUSAR',
            size_hint_y=None,
            height=60
        )
        self.btn_pausar.bind(on_press=self.pausar)
        self.add_widget(self.btn_pausar)

        # Botón detener
        self.btn_detener = Button(
            text='DETENER',
            size_hint_y=None,
            height=60
        )
        self.btn_detener.bind(on_press=self.detener)
        self.add_widget(self.btn_detener)

    def seleccionar_archivo(self, instance):
        """Simula selección de archivo por ahora"""
        self.label_estado.text = "Función de selección de archivo en desarrollo"
        print("Seleccionar archivo presionado")

    def reproducir(self, instance):
        """Inicia reproducción"""
        self.label_estado.text = "Reproduciendo..."
        self.reproduciendo = True
        self.pausado = False
        print("Reproducir presionado")

    def pausar(self, instance):
        """Pausa/continúa reproducción"""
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

    def detener(self, instance):
        """Detiene reproducción completamente"""
        self.label_estado.text = "Detenido"
        self.reproduciendo = False
        self.pausado = False
        self.btn_pausar.text = "PAUSAR"
        print("Deteniendo reproducción")

class ReproductorSimpleKivyApp(App):
    def build(self):
        return ReproductorSimpleApp()

if __name__ == '__main__':
    print("Iniciando Reproductor Android Simple...")
    print("Version sin emojis para pruebas")
    ReproductorSimpleKivyApp().run()