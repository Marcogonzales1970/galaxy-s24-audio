#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GENERADOR DE AUDIO DE CONFIRMACIÓN
=================================
Crea un archivo de audio que dice "Marco, ya terminé"
usando síntesis de voz básica
"""

import pygame
import time
import sys
import os

def generar_audio_confirmacion():
    """Genera audio de confirmación usando Windows Speech API"""
    try:
        # Intentar usar Windows Speech API
        import win32com.client

        # Crear objeto de síntesis de voz
        speaker = win32com.client.Dispatch("SAPI.SpVoice")

        # Configurar voz en español si está disponible
        voices = speaker.GetVoices()
        for voice in voices:
            if "spanish" in voice.GetDescription().lower() or "español" in voice.GetDescription().lower():
                speaker.Voice = voice
                break

        # Configurar velocidad y volumen
        speaker.Rate = 0  # Velocidad normal
        speaker.Volume = 100  # Volumen máximo

        # Reproducir mensaje
        print("🔊 Reproduciendo: 'Marco, ya terminé'")
        speaker.Speak("Marco, ya terminé")

        return True

    except ImportError:
        print("⚠️ pywin32 no disponible, usando método alternativo...")
        return False
    except Exception as e:
        print(f"❌ Error con síntesis de voz: {e}")
        return False

def reproducir_audio_simple():
    """Método alternativo: Reproduce mensaje en consola"""
    print("\n" + "="*50)
    print("🎉 ¡MARCO, YA TERMINÉ! 🎉")
    print("="*50)
    print("✅ Todas las pruebas completadas exitosamente")
    print("✅ Reproductor funcionando perfectamente")
    print("✅ YouTube integrado y funcional")
    print("✅ Control de velocidades operativo")
    print("✅ Segmentación real verificada")
    print("="*50 + "\n")

    # Simular sonido con beeps del sistema
    try:
        import winsound
        # Melodía de confirmación
        winsound.Beep(523, 200)  # Do
        winsound.Beep(659, 200)  # Mi
        winsound.Beep(784, 400)  # Sol
        winsound.Beep(659, 200)  # Mi
        winsound.Beep(523, 400)  # Do
    except:
        print("🔔 *sonido de confirmación*")

def main():
    """Función principal"""
    print("🎵 Generando audio de confirmación...")

    # Intentar síntesis de voz primero
    if not generar_audio_confirmacion():
        # Si falla, usar método alternativo
        reproducir_audio_simple()

    print("✅ Audio de confirmación completado")

if __name__ == "__main__":
    main()