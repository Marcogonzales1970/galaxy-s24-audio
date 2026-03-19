#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HERRAMIENTA DE CREACIÓN DE MÚSICA
===================================
Sintetizador + Secuenciador de pasos con exportación WAV.

Características:
  - 4 formas de onda: Seno, Cuadrada, Diente de sierra, Triangular
  - Secuenciador de 16 pasos × 12 notas (1 octava)
  - Control de BPM (60-200)
  - Efectos: volumen, envelope ADSR simplificado
  - Reproducción en tiempo real con pygame
  - Exportación a archivo WAV
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
import wave
import struct
import threading
import time
import tempfile

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


# ---------------------------------------------------------------------------
# Constantes musicales
# ---------------------------------------------------------------------------
SAMPLE_RATE = 44100
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
OCTAVE = 4  # octava base (C4 = 261.63 Hz)

def note_freq(note_index: int, octave: int = OCTAVE) -> float:
    """Devuelve la frecuencia en Hz para un índice de nota (0=C)."""
    semitones_from_a4 = (octave - 4) * 12 + note_index - 9
    return 440.0 * (2 ** (semitones_from_a4 / 12))


# ---------------------------------------------------------------------------
# Motor de síntesis
# ---------------------------------------------------------------------------
class Synthesizer:
    """Genera muestras de audio para una nota dada."""

    WAVEFORMS = ["Seno", "Cuadrada", "Diente de sierra", "Triangular"]

    def __init__(self):
        self.sample_rate = SAMPLE_RATE
        self.waveform = "Seno"
        self.volume = 0.6
        self.attack = 0.01    # segundos
        self.decay = 0.05
        self.sustain = 0.7    # nivel 0-1
        self.release = 0.1

    def generate(self, freq: float, duration: float) -> np.ndarray:
        """Genera un array de muestras float32 en [-1, 1]."""
        n_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, n_samples, endpoint=False)

        if self.waveform == "Seno":
            wave_data = np.sin(2 * np.pi * freq * t)
        elif self.waveform == "Cuadrada":
            wave_data = np.sign(np.sin(2 * np.pi * freq * t))
        elif self.waveform == "Diente de sierra":
            wave_data = 2 * (t * freq - np.floor(t * freq + 0.5))
        else:  # Triangular
            wave_data = 2 * np.abs(2 * (t * freq - np.floor(t * freq + 0.5))) - 1

        envelope = self._adsr(n_samples)
        return (wave_data * envelope * self.volume).astype(np.float32)

    def _adsr(self, n: int) -> np.ndarray:
        sr = self.sample_rate
        a = min(int(self.attack * sr), n)
        d = min(int(self.decay * sr), n - a)
        r = min(int(self.release * sr), n - a - d)
        s_len = n - a - d - r

        env = np.concatenate([
            np.linspace(0, 1, a),
            np.linspace(1, self.sustain, d),
            np.full(s_len, self.sustain),
            np.linspace(self.sustain, 0, r),
        ])
        return env[:n]


# ---------------------------------------------------------------------------
# Secuenciador
# ---------------------------------------------------------------------------
class Sequencer:
    """
    Cuadrícula de 16 pasos × N_NOTES notas.
    grid[paso][nota] = True/False
    """

    N_STEPS = 16
    N_NOTES = 12  # una octava

    def __init__(self, synth: Synthesizer):
        self.synth = synth
        self.bpm = 120
        self.grid = [[False] * self.N_NOTES for _ in range(self.N_STEPS)]
        self._playing = False
        self._thread: threading.Thread | None = None
        self._current_step = 0
        self._step_callback = None  # fn(step_index) para actualizar UI

    # ------------------------------------------------------------------
    def toggle(self, step: int, note: int):
        self.grid[step][note] = not self.grid[step][note]

    def clear(self):
        self.grid = [[False] * self.N_NOTES for _ in range(self.N_STEPS)]

    # ------------------------------------------------------------------
    def _step_duration(self) -> float:
        """Duración de un paso de corchea en segundos."""
        return 60.0 / self.bpm / 2  # 1/8 note

    def _render_step(self, step: int) -> np.ndarray | None:
        """Mezcla todas las notas activas en un paso."""
        duration = self._step_duration()
        active = [i for i, on in enumerate(self.grid[step]) if on]
        if not active:
            return None
        samples = np.zeros(int(SAMPLE_RATE * duration), dtype=np.float32)
        for note_idx in active:
            freq = note_freq(note_idx, OCTAVE)
            s = self.synth.generate(freq, duration)
            length = min(len(samples), len(s))
            samples[:length] += s[:length]
        # normalizar para evitar clipping
        peak = np.max(np.abs(samples))
        if peak > 1.0:
            samples /= peak
        return samples

    # ------------------------------------------------------------------
    def render_song(self) -> np.ndarray:
        """Renderiza la secuencia completa como array float32."""
        step_dur = self._step_duration()
        step_len = int(SAMPLE_RATE * step_dur)
        song = np.zeros(step_len * self.N_STEPS, dtype=np.float32)
        for i in range(self.N_STEPS):
            s = self._render_step(i)
            if s is not None:
                start = i * step_len
                length = min(step_len, len(s))
                song[start:start + length] += s[:length]
        peak = np.max(np.abs(song))
        if peak > 1.0:
            song /= peak
        return song

    # ------------------------------------------------------------------
    def export_wav(self, path: str):
        """Exporta la secuencia a un archivo WAV (16-bit, mono)."""
        song = self.render_song()
        pcm = (song * 32767).astype(np.int16)
        with wave.open(path, "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SAMPLE_RATE)
            wf.writeframes(pcm.tobytes())

    # ------------------------------------------------------------------
    def play(self, step_callback=None):
        if self._playing:
            return
        self._step_callback = step_callback
        self._playing = True
        self._thread = threading.Thread(target=self._play_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._playing = False
        if PYGAME_AVAILABLE:
            pygame.mixer.stop()

    def _play_loop(self):
        if not PYGAME_AVAILABLE:
            return
        pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1, buffer=512)
        step = 0
        while self._playing:
            self._current_step = step
            if self._step_callback:
                self._step_callback(step)

            samples = self._render_step(step)
            if samples is not None:
                pcm = (samples * 32767).astype(np.int16)
                sound = pygame.sndarray.make_sound(pcm.reshape(-1, 1)
                        if pygame.mixer.get_init()[2] == 2
                        else pcm)
                sound.play()

            time.sleep(self._step_duration())
            step = (step + 1) % self.N_STEPS

        self._current_step = -1
        if self._step_callback:
            self._step_callback(-1)


# ---------------------------------------------------------------------------
# Interfaz gráfica
# ---------------------------------------------------------------------------
class MusicCreationApp:
    BG = "#0d1117"
    FG = "#c9d1d9"
    ACCENT = "#58a6ff"
    ACTIVE_BTN = "#1f6feb"
    INACTIVE_BTN = "#21262d"
    STEP_ON = "#58a6ff"
    STEP_OFF = "#161b22"
    STEP_PLAY = "#f0883e"

    def __init__(self):
        self.synth = Synthesizer()
        self.seq = Sequencer(self.synth)
        self._build_ui()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------
    def _build_ui(self):
        self.root = tk.Tk()
        self.root.title("🎵 Herramienta de Creación de Música")
        self.root.configure(bg=self.BG)
        self.root.resizable(True, True)

        # --- Título ---
        tk.Label(self.root, text="HERRAMIENTA DE CREACIÓN DE MÚSICA",
                 bg=self.BG, fg=self.ACCENT,
                 font=("Consolas", 14, "bold")).pack(pady=(10, 4))

        # --- Panel de controles superiores ---
        ctrl_frame = tk.Frame(self.root, bg=self.BG)
        ctrl_frame.pack(fill="x", padx=10, pady=4)

        self._build_synth_controls(ctrl_frame)
        self._build_transport_controls(ctrl_frame)

        # --- Secuenciador ---
        self._build_sequencer()

        # --- Barra de estado ---
        self.status_var = tk.StringVar(value="Listo. Haz clic en los pasos para activarlos.")
        tk.Label(self.root, textvariable=self.status_var,
                 bg=self.BG, fg="#8b949e", font=("Consolas", 9),
                 anchor="w").pack(fill="x", padx=12, pady=(4, 8))

    # ------------------------------------------------------------------
    def _build_synth_controls(self, parent):
        frame = tk.LabelFrame(parent, text=" Sintetizador ",
                              bg=self.BG, fg=self.ACCENT,
                              font=("Consolas", 9, "bold"))
        frame.pack(side="left", padx=5, pady=2, fill="both")

        # Forma de onda
        tk.Label(frame, text="Forma de onda:", bg=self.BG, fg=self.FG,
                 font=("Consolas", 9)).grid(row=0, column=0, padx=6, pady=3, sticky="w")
        self.wave_var = tk.StringVar(value=self.synth.WAVEFORMS[0])
        wave_menu = ttk.Combobox(frame, textvariable=self.wave_var,
                                  values=self.synth.WAVEFORMS,
                                  state="readonly", width=16,
                                  font=("Consolas", 9))
        wave_menu.grid(row=0, column=1, padx=6, pady=3)
        wave_menu.bind("<<ComboboxSelected>>",
                       lambda _: setattr(self.synth, "waveform", self.wave_var.get()))

        # Volumen
        tk.Label(frame, text="Volumen:", bg=self.BG, fg=self.FG,
                 font=("Consolas", 9)).grid(row=1, column=0, padx=6, pady=3, sticky="w")
        self.vol_var = tk.DoubleVar(value=self.synth.volume)
        vol_slider = tk.Scale(frame, variable=self.vol_var, from_=0.0, to=1.0,
                              resolution=0.01, orient="horizontal", length=130,
                              bg=self.BG, fg=self.FG, highlightthickness=0,
                              troughcolor=self.INACTIVE_BTN, activebackground=self.ACCENT,
                              command=lambda v: setattr(self.synth, "volume", float(v)))
        vol_slider.grid(row=1, column=1, padx=6, pady=3)

        # Octava
        tk.Label(frame, text="Octava:", bg=self.BG, fg=self.FG,
                 font=("Consolas", 9)).grid(row=2, column=0, padx=6, pady=3, sticky="w")
        self.oct_var = tk.IntVar(value=OCTAVE)
        for i, oct_val in enumerate(range(3, 7)):
            tk.Radiobutton(frame, text=str(oct_val), variable=self.oct_var, value=oct_val,
                           bg=self.BG, fg=self.FG, selectcolor=self.ACTIVE_BTN,
                           activebackground=self.BG, font=("Consolas", 9),
                           command=self._on_octave_change
                           ).grid(row=2, column=1 + i, padx=2)

    # ------------------------------------------------------------------
    def _on_octave_change(self):
        global OCTAVE
        OCTAVE = self.oct_var.get()

    # ------------------------------------------------------------------
    def _build_transport_controls(self, parent):
        frame = tk.LabelFrame(parent, text=" Transporte ",
                              bg=self.BG, fg=self.ACCENT,
                              font=("Consolas", 9, "bold"))
        frame.pack(side="left", padx=5, pady=2, fill="both")

        # BPM
        tk.Label(frame, text="BPM:", bg=self.BG, fg=self.FG,
                 font=("Consolas", 9)).grid(row=0, column=0, padx=6, pady=4, sticky="w")
        self.bpm_var = tk.IntVar(value=self.seq.bpm)
        bpm_slider = tk.Scale(frame, variable=self.bpm_var, from_=60, to=200,
                              resolution=1, orient="horizontal", length=130,
                              bg=self.BG, fg=self.FG, highlightthickness=0,
                              troughcolor=self.INACTIVE_BTN, activebackground=self.ACCENT,
                              command=lambda v: setattr(self.seq, "bpm", int(v)))
        bpm_slider.grid(row=0, column=1, padx=6, pady=4)
        self.bpm_label = tk.Label(frame, textvariable=self.bpm_var,
                                   bg=self.BG, fg=self.ACCENT, font=("Consolas", 11, "bold"),
                                   width=4)
        self.bpm_label.grid(row=0, column=2, padx=2)

        # Botones play/stop/clear/export
        btn_frame = tk.Frame(frame, bg=self.BG)
        btn_frame.grid(row=1, column=0, columnspan=4, pady=6)

        self._make_btn(btn_frame, "▶  PLAY", self._on_play, self.ACTIVE_BTN).pack(side="left", padx=4)
        self._make_btn(btn_frame, "■  STOP", self._on_stop, "#6e7681").pack(side="left", padx=4)
        self._make_btn(btn_frame, "🗑  LIMPIAR", self._on_clear, "#6e7681").pack(side="left", padx=4)
        self._make_btn(btn_frame, "💾  EXPORTAR WAV", self._on_export, "#238636").pack(side="left", padx=4)

    def _make_btn(self, parent, text, cmd, color):
        return tk.Button(parent, text=text, command=cmd,
                         bg=color, fg="white", font=("Consolas", 9, "bold"),
                         relief="flat", padx=8, pady=4,
                         activebackground=self.ACCENT, activeforeground="white",
                         cursor="hand2")

    # ------------------------------------------------------------------
    def _build_sequencer(self):
        outer = tk.Frame(self.root, bg=self.BG)
        outer.pack(padx=10, pady=4, fill="both", expand=True)

        # Etiquetas de notas (columna izquierda)
        note_col = tk.Frame(outer, bg=self.BG)
        note_col.grid(row=0, column=0, sticky="ns")

        # Espacio para cabecera de pasos
        tk.Label(note_col, text="Nota", bg=self.BG, fg=self.ACCENT,
                 font=("Consolas", 8, "bold"), width=5).grid(row=0, column=0)

        self.note_labels = []
        for ni in range(Sequencer.N_NOTES - 1, -1, -1):
            lbl = tk.Label(note_col,
                           text=f"{NOTE_NAMES[ni]}{OCTAVE}",
                           bg=self.BG, fg=self.FG,
                           font=("Consolas", 8), width=5, height=2,
                           anchor="e")
            lbl.grid(row=ni + 1, column=0, sticky="ns")
            self.note_labels.append(lbl)

        # Cabecera de pasos
        steps_frame = tk.Frame(outer, bg=self.BG)
        steps_frame.grid(row=0, column=1, sticky="nsew")
        outer.columnconfigure(1, weight=1)

        header_row = tk.Frame(steps_frame, bg=self.BG)
        header_row.pack(fill="x")
        self.step_headers = []
        for si in range(Sequencer.N_STEPS):
            lbl = tk.Label(header_row,
                           text=str(si + 1),
                           bg=self.BG, fg="#8b949e",
                           font=("Consolas", 8), width=4)
            lbl.pack(side="left", padx=1)
            self.step_headers.append(lbl)

        # Botones del secuenciador
        self.step_btns: list[list[tk.Button]] = []
        for ni in range(Sequencer.N_NOTES - 1, -1, -1):
            row_btns = []
            row_frame = tk.Frame(steps_frame, bg=self.BG)
            row_frame.pack(fill="x", pady=1)
            for si in range(Sequencer.N_STEPS):
                is_black = NOTE_NAMES[ni] in {"C#", "D#", "F#", "G#", "A#"}
                off_color = "#1a1f26" if is_black else self.STEP_OFF
                btn = tk.Button(row_frame, text="",
                                bg=off_color, relief="flat",
                                width=3, height=1,
                                activebackground=self.STEP_ON,
                                cursor="hand2")
                btn.config(command=lambda s=si, n=ni, b=btn, c=off_color:
                           self._toggle_step(s, n, b, c))
                btn.pack(side="left", padx=1)
                row_btns.append(btn)
            self.step_btns.append(row_btns)

    # ------------------------------------------------------------------
    # Callbacks de UI
    # ------------------------------------------------------------------
    def _toggle_step(self, step: int, note: int, btn: tk.Button, off_color: str):
        self.seq.toggle(step, note)
        active = self.seq.grid[step][note]
        btn.config(bg=self.STEP_ON if active else off_color)

    def _on_play(self):
        if not PYGAME_AVAILABLE:
            messagebox.showerror("Error", "pygame no está instalado.\nInstálalo con: pip install pygame")
            return
        self.seq.play(step_callback=self._update_playhead)
        self.status_var.set("▶ Reproduciendo...")

    def _on_stop(self):
        self.seq.stop()
        self.status_var.set("■ Detenido.")

    def _on_clear(self):
        self.seq.clear()
        for row in self.step_btns:
            for btn in row:
                is_black = any(NOTE_NAMES[ni] in {"C#", "D#", "F#", "G#", "A#"}
                               for ni in range(Sequencer.N_NOTES)
                               if self.step_btns.index(row) == Sequencer.N_NOTES - 1 - ni)
                btn.config(bg=self.STEP_OFF)
        # Reset all buttons to off color
        for row_i, row in enumerate(self.step_btns):
            ni = Sequencer.N_NOTES - 1 - row_i
            is_black = NOTE_NAMES[ni] in {"C#", "D#", "F#", "G#", "A#"}
            off_c = "#1a1f26" if is_black else self.STEP_OFF
            for btn in row:
                btn.config(bg=off_c)
        self.status_var.set("Secuencia limpiada.")

    def _on_export(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".wav",
            filetypes=[("Archivo WAV", "*.wav"), ("Todos", "*.*")],
            title="Exportar como WAV"
        )
        if not path:
            return
        try:
            self.seq.export_wav(path)
            self.status_var.set(f"✅ Exportado: {os.path.basename(path)}")
            messagebox.showinfo("Exportación exitosa",
                                f"Archivo guardado en:\n{path}")
        except Exception as e:
            messagebox.showerror("Error al exportar", str(e))

    def _update_playhead(self, step: int):
        """Resalta la columna activa durante la reproducción."""
        def _update():
            for si, lbl in enumerate(self.step_headers):
                lbl.config(fg=self.STEP_PLAY if si == step else "#8b949e")
        self.root.after(0, _update)

    # ------------------------------------------------------------------
    def run(self):
        self.root.mainloop()
        self.seq.stop()


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------
def main():
    if not PYGAME_AVAILABLE:
        print("[ADVERTENCIA] pygame no encontrado. La reproducción en tiempo real no estará disponible.")
        print("             Instala con: pip install pygame")
        print("             La exportación WAV sigue funcionando.\n")

    app = MusicCreationApp()
    app.run()


if __name__ == "__main__":
    main()
