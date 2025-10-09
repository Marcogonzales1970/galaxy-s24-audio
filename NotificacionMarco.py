#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NOTIFICACIÓN PARA MARCO - AUDIO LISTO
====================================
✅ Reproduce mensaje de que el reproductor está listo
✅ Usa texto a voz de Windows
"""

import sys
import subprocess
import time

# Configurar encoding para Windows
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def reproducir_notificacion():
    """Reproduce notificación de audio usando texto a voz de Windows"""
    mensaje = "Marco, ya está listo el reproductor de audio con repeticiones automáticas"

    print("🔊 Reproduciendo notificación de audio...")
    print(f"📢 Mensaje: {mensaje}")

    try:
        # Usar PowerShell para texto a voz en Windows
        comando_powershell = f'''
        Add-Type -AssemblyName System.Speech;
        $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer;
        $synth.SelectVoice($synth.GetInstalledVoices() | Where-Object {{$_.VoiceInfo.Culture.Name -eq "es-ES"}} | Select-Object -First 1 | ForEach-Object {{$_.VoiceInfo.Name}});
        $synth.Rate = 0;
        $synth.Volume = 100;
        $synth.Speak("{mensaje}");
        '''

        # Ejecutar comando
        subprocess.run([
            "powershell",
            "-Command",
            comando_powershell
        ], check=True)

        print("✅ Notificación reproducida correctamente")

    except Exception as e:
        print(f"⚠️ Error con texto a voz, usando alternativa: {e}")

        # Alternativa: Usar beeps del sistema
        try:
            import winsound
            # Secuencia de beeps para llamar la atención
            for i in range(3):
                winsound.Beep(800, 500)  # 800Hz por 500ms
                time.sleep(0.2)
            winsound.Beep(1000, 1000)  # Beep final más largo
            print("🔊 Notificación con beeps del sistema")
        except:
            print("📢 MARCO, YA ESTÁ LISTO EL REPRODUCTOR!")

if __name__ == "__main__":
    print("🎵 REPRODUCTOR DE AUDIO COMPLETADO")
    print("="*50)
    print()
    print("🎯 PROBLEMA SOLUCIONADO:")
    print("   ✅ Progresión de segmentos GARANTIZADA")
    print("   ✅ Repeticiones EXACTAS como pediste")
    print("   ✅ Control matemático PERFECTO")
    print()
    print("📁 ARCHIVO A USAR:")
    print("   🎵 ReproductorSolucionado.py")
    print()
    print("🚀 CARACTERÍSTICAS:")
    print("   • Reproduce X segundos → Para → Repite Y veces → Continúa")
    print("   • Configuración flexible de intervalos y repeticiones")
    print("   • Interfaz intuitiva con archivos detectados automáticamente")
    print("   • Progresión visual en tiempo real")
    print("   • Sin bugs de segmentación")
    print()
    reproducir_notificacion()
    print()
    print("🎊 ¡LISTO PARA USAR!")
    print("="*50)