#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PRUEBA DE CARGA WAV
==================
Prueba automática del reproductor con el archivo descargado de YouTube
"""

import wave
import os
import sys

def probar_archivo_wav(archivo):
    """Prueba si el archivo WAV es válido y obtiene información"""
    try:
        with wave.open(archivo, 'rb') as wav_file:
            channels = wav_file.getnchannels()
            sample_width = wav_file.getsampwidth()
            sample_rate = wav_file.getframerate()
            frames_total = wav_file.getnframes()
            duracion = frames_total / sample_rate

        print(f"✅ ARCHIVO WAV VÁLIDO: {archivo}")
        print(f"📊 PROPIEDADES:")
        print(f"   • Canales: {channels}")
        print(f"   • Ancho de muestra: {sample_width} bytes")
        print(f"   • Frecuencia: {sample_rate} Hz")
        print(f"   • Frames totales: {frames_total:,}")
        print(f"   • Duración: {duracion:.2f} segundos ({duracion/60:.2f} minutos)")

        # Calcular segmentos para intervalos de 5 segundos
        intervalos = [5, 10, 15, 30]
        print(f"\n🔧 SEGMENTACIÓN ESTIMADA:")
        for intervalo in intervalos:
            segmentos = int(duracion // intervalo)
            if duracion % intervalo > 0:
                segmentos += 1
            print(f"   • Cada {intervalo}s: {segmentos} segmentos")

        return True

    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

def main():
    """Función principal"""
    archivo = "test_youtube_audio.wav"

    print("🎵 PRUEBA DE CARGA WAV")
    print("=" * 50)

    if not os.path.exists(archivo):
        print(f"❌ Archivo no encontrado: {archivo}")
        return False

    return probar_archivo_wav(archivo)

if __name__ == "__main__":
    if main():
        print("\n✅ PRUEBA COMPLETADA - Archivo listo para reproductor")
    else:
        print("\n❌ PRUEBA FALLIDA")