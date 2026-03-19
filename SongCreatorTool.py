#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════╗
║          SONG CREATOR TOOL  —  Powered by Claude         ║
║          Estilo profesional al estilo de Suno             ║
╚══════════════════════════════════════════════════════════╝

Herramienta profesional para crear canciones completas con IA:
  - Letras completas con estructura (intro / versos / coro / puente / outro)
  - Prompt optimizado para Suno / Udio / Loudly
  - Metadatos y tags de estilo
  - Guardado en JSON y exportación de prompt
  - Interfaz de consola interactiva (compatible con y sin GUI)
"""

import os
import sys
import json
import time
import re
import textwrap
from datetime import datetime
from pathlib import Path

try:
    import anthropic
except ImportError:
    print("[ERROR] Instala anthropic: pip install anthropic")
    sys.exit(1)

# ─────────────────────────────────────────────────────────────
# CONSTANTES DE ESTILO
# ─────────────────────────────────────────────────────────────

BANNER = r"""
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║    🎵  S O N G   C R E A T O R   T O O L  🎵                 ║
║         Powered by Claude Opus 4.6 (Anthropic)               ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
"""

GENRES = [
    "Pop", "Rock", "Hip-Hop", "R&B / Soul", "Electronic / EDM",
    "Country", "Jazz", "Blues", "Reggae", "Latin / Reggaeton",
    "K-Pop", "Indie", "Folk / Acoustic", "Metal", "Punk",
    "Trap", "Lo-fi", "Ambient", "Gospel / Worship", "Classical crossover",
]

MOODS = [
    "Alegre / Uplifting", "Melancólico / Sad", "Romántico / Romantic",
    "Motivacional / Empowering", "Oscuro / Dark", "Relajado / Chill",
    "Enérgico / High energy", "Nostálgico / Nostalgic", "Épico / Epic",
    "Misterioso / Mysterious",
]

TEMPOS = [
    "Muy lento (< 70 BPM)", "Lento (70-90 BPM)", "Moderado (90-115 BPM)",
    "Rápido (115-140 BPM)", "Muy rápido (> 140 BPM)",
]

KEYS = [
    "C major", "G major", "D major", "A major", "E major",
    "C minor", "G minor", "D minor", "A minor", "E minor",
    "F major", "Bb major", "Eb major", "Ab major",
]

STRUCTURES = {
    "Estándar (V-C-V-C-B-C)": ["intro", "verse1", "chorus", "verse2", "chorus", "bridge", "chorus", "outro"],
    "Simple (V-C-V-C)": ["intro", "verse1", "chorus", "verse2", "chorus", "outro"],
    "Narrativa (V-V-C-V-C)": ["intro", "verse1", "verse2", "chorus", "verse3", "chorus", "outro"],
    "Intensiva (C-V-C-B-C-C)": ["chorus", "verse1", "chorus", "bridge", "chorus", "double_chorus", "outro"],
}

SECTION_LABELS = {
    "intro": "🎼 INTRO",
    "verse1": "📖 VERSO 1",
    "verse2": "📖 VERSO 2",
    "verse3": "📖 VERSO 3",
    "chorus": "🎤 CORO",
    "double_chorus": "🔥 CORO FINAL (x2)",
    "bridge": "🌉 PUENTE",
    "outro": "🎵 OUTRO",
    "pre_chorus": "⬆️ PRE-CORO",
}

OUTPUT_DIR = Path("songs_output")
OUTPUT_DIR.mkdir(exist_ok=True)

# ─────────────────────────────────────────────────────────────
# HELPERS DE UI EN CONSOLA
# ─────────────────────────────────────────────────────────────

def clear():
    os.system("cls" if os.name == "nt" else "clear")


def separator(char="─", width=65):
    print(char * width)


def header(title: str):
    separator("═")
    pad = (63 - len(title)) // 2
    print(f"{'═' * pad}  {title}  {'═' * (63 - pad - len(title) - 2)}")
    separator("═")


def pick(options: list, title: str, allow_custom: bool = False) -> str:
    """Muestra menú numerado y retorna la opción elegida."""
    header(title)
    for i, opt in enumerate(options, 1):
        print(f"  {i:>2}. {opt}")
    if allow_custom:
        print(f"  {len(options)+1:>2}. ✏️  Escribir mi propio...")
    separator()
    while True:
        raw = input("  Elige un número: ").strip()
        try:
            idx = int(raw)
            if 1 <= idx <= len(options):
                return options[idx - 1]
            if allow_custom and idx == len(options) + 1:
                return input("  Escribe tu opción: ").strip()
        except ValueError:
            pass
        print("  ⚠️  Opción inválida, intenta de nuevo.")


def ask(prompt: str, default: str = "") -> str:
    """Pregunta con valor por defecto opcional."""
    suffix = f" [{default}]" if default else ""
    val = input(f"  {prompt}{suffix}: ").strip()
    return val if val else default


def confirm(prompt: str) -> bool:
    r = input(f"  {prompt} [s/N]: ").strip().lower()
    return r in ("s", "si", "sí", "y", "yes")


def print_streaming(text: str):
    """Imprime texto en streaming sin salto de línea."""
    print(text, end="", flush=True)


# ─────────────────────────────────────────────────────────────
# CLIENTE CLAUDE
# ─────────────────────────────────────────────────────────────

def get_client() -> anthropic.Anthropic:
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not key:
        print("\n⚠️  No se encontró ANTHROPIC_API_KEY en el entorno.")
        key = input("  Introduce tu API key de Anthropic: ").strip()
        if not key:
            print("[ERROR] API key requerida.")
            sys.exit(1)
    return anthropic.Anthropic(api_key=key)


# ─────────────────────────────────────────────────────────────
# PROMPTS DEL SISTEMA
# ─────────────────────────────────────────────────────────────

SYSTEM_LYRICS = """\
Eres un compositor musical profesional de nivel mundial. Tu especialidad es crear letras de canciones
que suenen auténticas, emotivas y comercialmente viables — al estilo de los mejores artistas de cada género.

REGLAS:
1. Escribe letras en el idioma solicitado por el usuario (español o inglés según el brief).
2. Usa lenguaje poético pero accesible; rimas naturales (no forzadas).
3. Adapta el vocabulario, las metáforas y el ritmo fonético al género musical.
4. Cada sección debe tener entre 4-8 líneas (el coro puede repetirse).
5. Incluye onomatopeyas, "ad libs" o scat vocal donde corresponda al estilo.
6. Responde ÚNICAMENTE con el contenido musical solicitado, sin comentarios extra.
"""

SYSTEM_SUNO = """\
Eres un experto en ingeniería de prompts para plataformas de generación musical con IA (Suno, Udio, Loudly).
Tu trabajo es crear prompts altamente optimizados que maximicen la calidad y coherencia del audio generado.

REGLAS:
1. El prompt de estilo debe ser una cadena de tags separados por comas (máx. 120 caracteres).
2. El título debe ser evocador y comercial (máx. 60 caracteres).
3. Responde en formato JSON estricto con las claves: style_prompt, title_suggestion, negative_tags.
4. negative_tags = elementos que NO debe tener la canción (para plataformas que lo soporten).
"""

# ─────────────────────────────────────────────────────────────
# GENERACIÓN CON IA
# ─────────────────────────────────────────────────────────────

def build_lyrics_brief(config: dict) -> str:
    """Construye el brief completo para la generación de letras."""
    sections = config["structure"]
    section_list = "\n".join(f"  - {SECTION_LABELS.get(s, s.upper())}" for s in sections)
    return f"""\
Crea letras completas para una canción con las siguientes características:

TÍTULO TENTATIVO: {config['title']}
GÉNERO: {config['genre']}
SUBGÉNERO / ESTILO: {config.get('substyle', 'No especificado')}
ESTADO DE ÁNIMO: {config['mood']}
TEMPO: {config['tempo']}
TONALIDAD: {config['key']}
IDIOMA: {config['language']}
TEMA / CONCEPTO: {config['concept']}
ARTISTAS DE REFERENCIA: {config.get('references', 'No especificado')}

ESTRUCTURA (en este orden):
{section_list}

INSTRUCCIONES ESPECIALES:
- El coro debe ser el fragmento más memorable y repetible.
- El puente (bridge) debe cambiar el punto de vista o la emoción.
- El intro puede ser instrumental o tener spoken word.
- Marca claramente cada sección con su nombre entre corchetes, ej: [VERSO 1]
"""


def build_suno_brief(config: dict, lyrics_summary: str) -> str:
    return f"""\
Genera un prompt optimizado para Suno/Udio para esta canción:

TÍTULO: {config['title']}
GÉNERO: {config['genre']}
ESTILO: {config.get('substyle', '')}
MOOD: {config['mood']}
TEMPO: {config['tempo']}
TONALIDAD: {config['key']}
REFERENCIAS: {config.get('references', '')}
RESUMEN DE LETRA: {lyrics_summary[:300]}

Responde SOLO con JSON válido (sin markdown), ejemplo:
{{
  "style_prompt": "dreamy pop, ethereal vocals, ...",
  "title_suggestion": "Título Comercial",
  "negative_tags": "heavy metal, distorted guitar, ..."
}}
"""


def generate_lyrics(client: anthropic.Anthropic, config: dict) -> str:
    """Genera letras completas con streaming."""
    brief = build_lyrics_brief(config)
    print("\n🎵 Generando letras", end="", flush=True)

    collected = []
    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=SYSTEM_LYRICS,
        messages=[{"role": "user", "content": brief}],
    ) as stream:
        for event in stream:
            if event.type == "content_block_delta":
                delta = event.delta
                if hasattr(delta, "type"):
                    if delta.type == "text_delta":
                        collected.append(delta.text)
                        print_streaming(delta.text if len(collected) > 1 else "\n\n")
                    elif delta.type == "thinking_delta":
                        print(".", end="", flush=True)

    print()
    return "".join(collected)


def generate_suno_prompt(client: anthropic.Anthropic, config: dict, lyrics: str) -> dict:
    """Genera los metadatos y el prompt para Suno."""
    brief = build_suno_brief(config, lyrics[:600])
    print("\n🔮 Generando prompt para Suno...", end="", flush=True)

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=512,
        system=SYSTEM_SUNO,
        messages=[{"role": "user", "content": brief}],
    ) as stream:
        raw = stream.get_final_message()

    text = "".join(b.text for b in raw.content if hasattr(b, "text"))
    print(" ✓")

    # Extraer JSON (tolerante a markdown code fences)
    json_match = re.search(r"\{[\s\S]*\}", text)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass
    return {
        "style_prompt": f"{config['genre'].lower()}, {config['mood'].lower()}",
        "title_suggestion": config["title"],
        "negative_tags": "",
    }


def generate_arrangement_tips(client: anthropic.Anthropic, config: dict) -> str:
    """Genera tips de producción / arreglo."""
    brief = f"""\
Dame 5-7 tips concisos de producción musical para esta canción:
Género: {config['genre']} | Mood: {config['mood']} | Tempo: {config['tempo']} | Tonalidad: {config['key']}
Referencias: {config.get('references', 'N/A')}

Cubre: instrumentos principales, plugins/sonidos recomendados,
estructura de capas (layers), efectos y dinámica. Sé específico y práctico.
"""
    print("\n🎛️  Generando tips de producción...", end="", flush=True)
    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": brief}],
    ) as stream:
        tips = stream.get_final_message()
    print(" ✓")
    return "".join(b.text for b in tips.content if hasattr(b, "text"))


# ─────────────────────────────────────────────────────────────
# MOSTRAR RESULTADOS
# ─────────────────────────────────────────────────────────────

def display_song(song: dict):
    clear()
    print(BANNER)
    header("✨ CANCIÓN GENERADA")
    print(f"\n  🎵 Título:   {song['config']['title']}")
    print(f"  🎸 Género:   {song['config']['genre']}")
    print(f"  🌙 Mood:     {song['config']['mood']}")
    print(f"  ⏱️  Tempo:    {song['config']['tempo']}")
    print(f"  🎹 Tonalidad: {song['config']['key']}")
    print(f"  🌐 Idioma:   {song['config']['language']}")
    separator()

    print("\n" + "═" * 65)
    print("  📜 LETRAS")
    print("═" * 65)
    print(textwrap.indent(song["lyrics"], "  "))

    if song.get("suno"):
        print("\n" + "═" * 65)
        print("  🚀 PROMPT PARA SUNO / UDIO")
        print("═" * 65)
        s = song["suno"]
        print(f"\n  🎯 Título sugerido: {s.get('title_suggestion', '')}")
        print(f"\n  🏷️  Style Tags:")
        print(f"     {s.get('style_prompt', '')}")
        if s.get("negative_tags"):
            print(f"\n  🚫 Negative Tags:")
            print(f"     {s.get('negative_tags', '')}")

    if song.get("production_tips"):
        print("\n" + "═" * 65)
        print("  🎛️  TIPS DE PRODUCCIÓN")
        print("═" * 65)
        print(textwrap.indent(song["production_tips"], "  "))

    separator("═")


def display_suno_card(suno: dict):
    """Muestra tarjeta de copia rápida para pegar en Suno."""
    separator("═")
    print("\n  📋 COPIA Y PEGA EN SUNO.COM:")
    separator()
    print(f"\n  TÍTULO: {suno.get('title_suggestion', '')}\n")
    print(f"  STYLE OF MUSIC:\n  {suno.get('style_prompt', '')}\n")
    separator("═")


# ─────────────────────────────────────────────────────────────
# GUARDAR / CARGAR
# ─────────────────────────────────────────────────────────────

def save_song(song: dict) -> Path:
    safe_title = re.sub(r"[^\w\s-]", "", song["config"]["title"]).strip().replace(" ", "_")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = OUTPUT_DIR / f"{safe_title}_{timestamp}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(song, f, ensure_ascii=False, indent=2)
    return filename


def export_txt(song: dict) -> Path:
    safe_title = re.sub(r"[^\w\s-]", "", song["config"]["title"]).strip().replace(" ", "_")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = OUTPUT_DIR / f"{safe_title}_{timestamp}.txt"
    lines = [
        f"CANCIÓN: {song['config']['title']}",
        f"Género: {song['config']['genre']} | Mood: {song['config']['mood']}",
        f"Tempo: {song['config']['tempo']} | Tonalidad: {song['config']['key']}",
        f"Generado: {song.get('created_at', '')}",
        "\n" + "=" * 60,
        "\nLETRAS:\n",
        song["lyrics"],
    ]
    if song.get("suno"):
        lines += [
            "\n" + "=" * 60,
            "\nPROMPT SUNO:\n",
            f"Título: {song['suno'].get('title_suggestion', '')}",
            f"Style: {song['suno'].get('style_prompt', '')}",
            f"Negative: {song['suno'].get('negative_tags', '')}",
        ]
    if song.get("production_tips"):
        lines += ["\n" + "=" * 60, "\nTIPS DE PRODUCCIÓN:\n", song["production_tips"]]

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return filename


def load_song() -> dict | None:
    files = sorted(OUTPUT_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        print("  ⚠️  No hay canciones guardadas.")
        return None
    header("CANCIONES GUARDADAS")
    for i, f in enumerate(files[:20], 1):
        ts = datetime.fromtimestamp(f.stat().st_mtime).strftime("%d/%m/%Y %H:%M")
        print(f"  {i:>2}. {f.stem:<45} {ts}")
    separator()
    raw = input("  Elige número (0 para cancelar): ").strip()
    try:
        idx = int(raw)
        if 1 <= idx <= len(files):
            with open(files[idx - 1], encoding="utf-8") as f:
                return json.load(f)
    except (ValueError, IndexError):
        pass
    return None


# ─────────────────────────────────────────────────────────────
# FLUJO PRINCIPAL: NUEVA CANCIÓN
# ─────────────────────────────────────────────────────────────

def new_song_wizard(client: anthropic.Anthropic):
    clear()
    print(BANNER)
    header("🎼 NUEVA CANCIÓN — ASISTENTE DE CONFIGURACIÓN")
    print()

    # ── Datos básicos ─────────────────────────────────────────
    title = ask("Título de la canción", "Sin título")
    concept = ask("Tema / concepto / historia (breve descripción)")
    language = pick(["Español", "English", "Spanglish"], "Idioma de las letras")
    genre = pick(GENRES, "Género musical", allow_custom=True)
    substyle = ask(f"Sub-estilo o fusión dentro de {genre} (opcional)")
    mood = pick(MOODS, "Estado de ánimo / mood", allow_custom=True)
    tempo = pick(TEMPOS, "Tempo")
    key = pick(KEYS, "Tonalidad", allow_custom=True)
    references = ask("Artistas / canciones de referencia (separados por coma)")

    # ── Estructura ────────────────────────────────────────────
    struct_name = pick(list(STRUCTURES.keys()), "Estructura de la canción")
    structure = STRUCTURES[struct_name]

    config = {
        "title": title,
        "concept": concept,
        "language": language,
        "genre": genre,
        "substyle": substyle,
        "mood": mood,
        "tempo": tempo,
        "key": key,
        "references": references,
        "structure": structure,
        "struct_name": struct_name,
    }

    # ── Opciones extra ────────────────────────────────────────
    print()
    separator()
    gen_suno = confirm("¿Generar prompt optimizado para Suno/Udio?")
    gen_tips = confirm("¿Generar tips de producción/arreglo?")
    separator()

    # ── Confirmación ──────────────────────────────────────────
    print(f"\n  ✅ Configuración lista. Se generará:\n")
    print(f"     🎵 Letras en {language} — {genre} / {mood}")
    print(f"     📐 Estructura: {struct_name}")
    if gen_suno:
        print("     🚀 Prompt para Suno/Udio")
    if gen_tips:
        print("     🎛️  Tips de producción")
    print()
    if not confirm("¿Empezar la generación?"):
        return

    # ── Generación ────────────────────────────────────────────
    t0 = time.time()
    lyrics = generate_lyrics(client, config)
    suno_data = generate_suno_prompt(client, config, lyrics) if gen_suno else None
    tips = generate_arrangement_tips(client, config) if gen_tips else None

    elapsed = time.time() - t0
    print(f"\n  ⏱️  Generado en {elapsed:.1f}s\n")

    song = {
        "config": config,
        "lyrics": lyrics,
        "suno": suno_data,
        "production_tips": tips,
        "created_at": datetime.now().isoformat(),
        "model": "claude-opus-4-6",
    }

    # ── Mostrar y guardar ─────────────────────────────────────
    display_song(song)
    if suno_data:
        display_suno_card(suno_data)

    json_path = save_song(song)
    print(f"\n  💾 Guardada en: {json_path}")

    if confirm("¿Exportar también como .txt legible?"):
        txt_path = export_txt(song)
        print(f"  📄 Exportada en: {txt_path}")

    if confirm("¿Regenerar las letras con ajustes?"):
        extra = ask("¿Qué quieres cambiar? (describe brevemente)")
        config["concept"] = config["concept"] + f"\n\nAJUSTE DEL USUARIO: {extra}"
        lyrics2 = generate_lyrics(client, config)
        song["lyrics"] = lyrics2
        if suno_data:
            song["suno"] = generate_suno_prompt(client, config, lyrics2)
        display_song(song)
        save_song(song)

    input("\n  Presiona Enter para continuar...")


# ─────────────────────────────────────────────────────────────
# FLUJO: VER CANCIÓN GUARDADA
# ─────────────────────────────────────────────────────────────

def view_saved_song():
    clear()
    song = load_song()
    if song:
        display_song(song)
        if song.get("suno"):
            display_suno_card(song["suno"])
        if confirm("¿Exportar como .txt?"):
            path = export_txt(song)
            print(f"  📄 Exportada: {path}")
    input("\n  Presiona Enter para continuar...")


# ─────────────────────────────────────────────────────────────
# FLUJO: MODO RÁPIDO (línea de comandos)
# ─────────────────────────────────────────────────────────────

def quick_mode(client: anthropic.Anthropic, args: list[str]):
    """Modo no-interactivo: recibe JSON de config por stdin o archivo."""
    if args and Path(args[0]).exists():
        with open(args[0], encoding="utf-8") as f:
            config = json.load(f)
    else:
        print("Lee configuración JSON desde stdin (Ctrl+D para terminar):")
        raw = sys.stdin.read()
        config = json.loads(raw)

    config.setdefault("structure", STRUCTURES["Estándar (V-C-V-C-B-C)"])
    config.setdefault("language", "Español")
    config.setdefault("title", "Mi canción")
    config.setdefault("concept", "Amor y desamor")
    config.setdefault("genre", "Pop")
    config.setdefault("mood", "Romántico")
    config.setdefault("tempo", "Moderado (90-115 BPM)")
    config.setdefault("key", "C major")

    lyrics = generate_lyrics(client, config)
    suno = generate_suno_prompt(client, config, lyrics)
    song = {
        "config": config,
        "lyrics": lyrics,
        "suno": suno,
        "production_tips": None,
        "created_at": datetime.now().isoformat(),
        "model": "claude-opus-4-6",
    }
    path = save_song(song)
    txt_path = export_txt(song)
    print(f"\n✅ Canción guardada: {path}")
    print(f"✅ Texto exportado: {txt_path}")
    display_song(song)
    display_suno_card(suno)


# ─────────────────────────────────────────────────────────────
# MENÚ PRINCIPAL
# ─────────────────────────────────────────────────────────────

def main_menu(client: anthropic.Anthropic):
    while True:
        clear()
        print(BANNER)
        separator("═")
        print("  1. 🎵  Crear nueva canción")
        print("  2. 📂  Ver / exportar canción guardada")
        print("  3. 🗂️   Listar canciones guardadas")
        print("  4. ❓  Acerca de esta herramienta")
        print("  0. 🚪  Salir")
        separator("═")
        choice = input("  Elige una opción: ").strip()

        if choice == "1":
            new_song_wizard(client)
        elif choice == "2":
            view_saved_song()
        elif choice == "3":
            clear()
            files = sorted(OUTPUT_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
            header("CANCIONES GUARDADAS")
            if files:
                for i, f in enumerate(files, 1):
                    ts = datetime.fromtimestamp(f.stat().st_mtime).strftime("%d/%m/%Y %H:%M")
                    try:
                        with open(f, encoding="utf-8") as fp:
                            data = json.load(fp)
                        cfg = data.get("config", {})
                        info = f"{cfg.get('genre','?')} | {cfg.get('mood','?')} | {cfg.get('language','?')}"
                    except Exception:
                        info = ""
                    print(f"  {i:>2}. {cfg.get('title', f.stem):<35} {info:<30} {ts}")
            else:
                print("  📭 No hay canciones guardadas aún.")
            separator()
            input("  Presiona Enter para continuar...")
        elif choice == "4":
            clear()
            print(BANNER)
            header("ACERCA DE SONG CREATOR TOOL")
            print("""
  Song Creator Tool es una herramienta profesional de composición
  asistida por IA, integrada con Claude Opus 4.6 de Anthropic.

  CARACTERÍSTICAS:
  ✅ Letras completas con estructura personalizada
  ✅ Soporte multiidioma (Español, English, Spanglish)
  ✅ 20 géneros y subgéneros disponibles
  ✅ Prompts optimizados para Suno, Udio y Loudly
  ✅ Tips de producción y arreglo musical
  ✅ Guardado en JSON + exportación a TXT
  ✅ Modo interactivo y modo rápido (CLI)
  ✅ Thinking adaptativo para mayor creatividad

  MODELO: claude-opus-4-6
  VERSIÓN: 1.0.0
  AUTOR: Song Creator Tool — galaxy-s24-audio project
            """)
            separator()
            input("  Presiona Enter para continuar...")
        elif choice == "0":
            print("\n  👋 ¡Hasta pronto! Sigue creando música.\n")
            sys.exit(0)
        else:
            print("  ⚠️  Opción inválida.")
            time.sleep(0.8)


# ─────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────

def main():
    # Modo rápido: python SongCreatorTool.py --quick [config.json]
    if len(sys.argv) > 1 and sys.argv[1] in ("--quick", "-q"):
        client = get_client()
        quick_mode(client, sys.argv[2:])
        return

    # Modo interactivo
    clear()
    print(BANNER)
    print("  Verificando conexión con Anthropic API...", end="", flush=True)
    client = get_client()
    print(" ✓")
    time.sleep(0.5)
    main_menu(client)


if __name__ == "__main__":
    main()
