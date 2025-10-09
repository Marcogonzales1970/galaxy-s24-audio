import json
import os
import tkinter as tk
from tkinter import ttk, colorchooser, messagebox, filedialog
from PIL import Image, ImageTk, ImageFilter, ImageEnhance
import colorsys
import math

class ThemeSystem:
    def __init__(self):
        # Configuración de archivos
        self.themes_dir = "themes"
        self.current_theme_file = "current_theme.json"
        self.custom_themes_file = "custom_themes.json"

        # Crear directorio de temas si no existe
        if not os.path.exists(self.themes_dir):
            os.makedirs(self.themes_dir)

        # Variables de tema actual
        self.current_theme = None
        self.theme_callbacks = []

        # Temas predefinidos
        self.predefined_themes = {
            "Dark Modern": {
                "name": "Dark Modern",
                "type": "dark",
                "colors": {
                    "bg_primary": "#1e1e1e",
                    "bg_secondary": "#2d2d2d",
                    "bg_tertiary": "#3c3c3c",
                    "fg_primary": "#ffffff",
                    "fg_secondary": "#cccccc",
                    "fg_disabled": "#666666",
                    "accent_primary": "#0078d4",
                    "accent_secondary": "#106ebe",
                    "success": "#16c60c",
                    "warning": "#ffb900",
                    "error": "#d13438",
                    "info": "#00bcf2"
                },
                "fonts": {
                    "default": ("Segoe UI", 10),
                    "heading": ("Segoe UI", 14, "bold"),
                    "code": ("Consolas", 10),
                    "button": ("Segoe UI", 10)
                },
                "effects": {
                    "shadow": True,
                    "gradient": True,
                    "blur": False,
                    "transparency": 0.95
                }
            },

            "Light Elegance": {
                "name": "Light Elegance",
                "type": "light",
                "colors": {
                    "bg_primary": "#ffffff",
                    "bg_secondary": "#f8f9fa",
                    "bg_tertiary": "#e9ecef",
                    "fg_primary": "#212529",
                    "fg_secondary": "#495057",
                    "fg_disabled": "#adb5bd",
                    "accent_primary": "#0d6efd",
                    "accent_secondary": "#0b5ed7",
                    "success": "#198754",
                    "warning": "#ffc107",
                    "error": "#dc3545",
                    "info": "#0dcaf0"
                },
                "fonts": {
                    "default": ("Segoe UI", 10),
                    "heading": ("Segoe UI", 14, "bold"),
                    "code": ("Courier New", 10),
                    "button": ("Segoe UI", 10)
                },
                "effects": {
                    "shadow": True,
                    "gradient": False,
                    "blur": False,
                    "transparency": 1.0
                }
            },

            "Ocean Blue": {
                "name": "Ocean Blue",
                "type": "dark",
                "colors": {
                    "bg_primary": "#0f1419",
                    "bg_secondary": "#1e2328",
                    "bg_tertiary": "#2d3238",
                    "fg_primary": "#e6e6e6",
                    "fg_secondary": "#b3b3b3",
                    "fg_disabled": "#666666",
                    "accent_primary": "#00bcd4",
                    "accent_secondary": "#00acc1",
                    "success": "#4caf50",
                    "warning": "#ff9800",
                    "error": "#f44336",
                    "info": "#2196f3"
                },
                "fonts": {
                    "default": ("Arial", 10),
                    "heading": ("Arial", 14, "bold"),
                    "code": ("Monaco", 10),
                    "button": ("Arial", 10)
                },
                "effects": {
                    "shadow": True,
                    "gradient": True,
                    "blur": True,
                    "transparency": 0.9
                }
            },

            "Forest Green": {
                "name": "Forest Green",
                "type": "dark",
                "colors": {
                    "bg_primary": "#1a2e1a",
                    "bg_secondary": "#2a3e2a",
                    "bg_tertiary": "#3a4e3a",
                    "fg_primary": "#e8f5e8",
                    "fg_secondary": "#c8e6c8",
                    "fg_disabled": "#6b7b6b",
                    "accent_primary": "#4caf50",
                    "accent_secondary": "#45a049",
                    "success": "#66bb6a",
                    "warning": "#ffa726",
                    "error": "#ef5350",
                    "info": "#42a5f5"
                },
                "fonts": {
                    "default": ("Verdana", 10),
                    "heading": ("Verdana", 14, "bold"),
                    "code": ("Courier New", 10),
                    "button": ("Verdana", 10)
                },
                "effects": {
                    "shadow": True,
                    "gradient": True,
                    "blur": False,
                    "transparency": 0.92
                }
            },

            "Sunset Orange": {
                "name": "Sunset Orange",
                "type": "warm",
                "colors": {
                    "bg_primary": "#2e1a0a",
                    "bg_secondary": "#3e2a1a",
                    "bg_tertiary": "#4e3a2a",
                    "fg_primary": "#fff8f0",
                    "fg_secondary": "#efe8e0",
                    "fg_disabled": "#8b7b6b",
                    "accent_primary": "#ff6b35",
                    "accent_secondary": "#e55a2b",
                    "success": "#7cb342",
                    "warning": "#ffb74d",
                    "error": "#e57373",
                    "info": "#64b5f6"
                },
                "fonts": {
                    "default": ("Georgia", 10),
                    "heading": ("Georgia", 14, "bold"),
                    "code": ("Menlo", 10),
                    "button": ("Georgia", 10)
                },
                "effects": {
                    "shadow": True,
                    "gradient": True,
                    "blur": False,
                    "transparency": 0.93
                }
            },

            "Purple Cosmos": {
                "name": "Purple Cosmos",
                "type": "dark",
                "colors": {
                    "bg_primary": "#1a0d1a",
                    "bg_secondary": "#2a1d2a",
                    "bg_tertiary": "#3a2d3a",
                    "fg_primary": "#f8f0f8",
                    "fg_secondary": "#e8d0e8",
                    "fg_disabled": "#7b6b7b",
                    "accent_primary": "#9c27b0",
                    "accent_secondary": "#8e24aa",
                    "success": "#7e57c2",
                    "warning": "#ffa726",
                    "error": "#e91e63",
                    "info": "#673ab7"
                },
                "fonts": {
                    "default": ("Trebuchet MS", 10),
                    "heading": ("Trebuchet MS", 14, "bold"),
                    "code": ("Source Code Pro", 10),
                    "button": ("Trebuchet MS", 10)
                },
                "effects": {
                    "shadow": True,
                    "gradient": True,
                    "blur": True,
                    "transparency": 0.88
                }
            },

            "High Contrast": {
                "name": "High Contrast",
                "type": "accessibility",
                "colors": {
                    "bg_primary": "#000000",
                    "bg_secondary": "#1a1a1a",
                    "bg_tertiary": "#333333",
                    "fg_primary": "#ffffff",
                    "fg_secondary": "#ffff00",
                    "fg_disabled": "#808080",
                    "accent_primary": "#00ff00",
                    "accent_secondary": "#00cc00",
                    "success": "#00ff00",
                    "warning": "#ffff00",
                    "error": "#ff0000",
                    "info": "#00ffff"
                },
                "fonts": {
                    "default": ("Arial", 12),
                    "heading": ("Arial", 16, "bold"),
                    "code": ("Courier New", 12),
                    "button": ("Arial", 12)
                },
                "effects": {
                    "shadow": False,
                    "gradient": False,
                    "blur": False,
                    "transparency": 1.0
                }
            },

            "Retro Gaming": {
                "name": "Retro Gaming",
                "type": "special",
                "colors": {
                    "bg_primary": "#0f0f23",
                    "bg_secondary": "#1a1a2e",
                    "bg_tertiary": "#16213e",
                    "fg_primary": "#00ff41",
                    "fg_secondary": "#00cc33",
                    "fg_disabled": "#005511",
                    "accent_primary": "#ff6b00",
                    "accent_secondary": "#e55a00",
                    "success": "#00ff00",
                    "warning": "#ffff00",
                    "error": "#ff0040",
                    "info": "#00aaff"
                },
                "fonts": {
                    "default": ("Courier New", 10),
                    "heading": ("Courier New", 14, "bold"),
                    "code": ("Courier New", 10),
                    "button": ("Courier New", 10)
                },
                "effects": {
                    "shadow": True,
                    "gradient": False,
                    "blur": False,
                    "transparency": 1.0
                }
            }
        }

        # Cargar tema actual o usar por defecto
        self.load_current_theme()

        # Cargar temas personalizados
        self.custom_themes = self.load_custom_themes()

    def save_current_theme(self):
        """Guardar tema actual"""
        try:
            with open(self.current_theme_file, 'w') as f:
                json.dump(self.current_theme, f, indent=2)
        except Exception as e:
            print(f"Error guardando tema actual: {e}")

    def load_current_theme(self):
        """Cargar tema actual"""
        try:
            if os.path.exists(self.current_theme_file):
                with open(self.current_theme_file, 'r') as f:
                    self.current_theme = json.load(f)
            else:
                # Usar tema por defecto
                self.current_theme = self.predefined_themes["Dark Modern"].copy()
        except Exception as e:
            print(f"Error cargando tema: {e}")
            self.current_theme = self.predefined_themes["Dark Modern"].copy()

    def load_custom_themes(self):
        """Cargar temas personalizados"""
        try:
            if os.path.exists(self.custom_themes_file):
                with open(self.custom_themes_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error cargando temas personalizados: {e}")
        return {}

    def save_custom_themes(self):
        """Guardar temas personalizados"""
        try:
            with open(self.custom_themes_file, 'w') as f:
                json.dump(self.custom_themes, f, indent=2)
        except Exception as e:
            print(f"Error guardando temas personalizados: {e}")

    def apply_theme(self, theme_name):
        """Aplicar tema por nombre"""
        theme = None

        # Buscar en temas predefinidos
        if theme_name in self.predefined_themes:
            theme = self.predefined_themes[theme_name].copy()

        # Buscar en temas personalizados
        elif theme_name in self.custom_themes:
            theme = self.custom_themes[theme_name].copy()

        if theme:
            self.current_theme = theme
            self.save_current_theme()
            self.notify_theme_change()
            return True

        return False

    def create_custom_theme(self, name, base_theme=None):
        """Crear tema personalizado"""
        if base_theme and base_theme in self.predefined_themes:
            new_theme = self.predefined_themes[base_theme].copy()
        else:
            new_theme = self.current_theme.copy()

        new_theme["name"] = name
        new_theme["type"] = "custom"

        self.custom_themes[name] = new_theme
        self.save_custom_themes()

        return new_theme

    def modify_theme_color(self, color_key, new_color):
        """Modificar color del tema actual"""
        if "colors" not in self.current_theme:
            self.current_theme["colors"] = {}

        self.current_theme["colors"][color_key] = new_color
        self.save_current_theme()
        self.notify_theme_change()

    def modify_theme_font(self, font_key, new_font):
        """Modificar fuente del tema actual"""
        if "fonts" not in self.current_theme:
            self.current_theme["fonts"] = {}

        self.current_theme["fonts"][font_key] = new_font
        self.save_current_theme()
        self.notify_theme_change()

    def modify_theme_effect(self, effect_key, value):
        """Modificar efecto del tema actual"""
        if "effects" not in self.current_theme:
            self.current_theme["effects"] = {}

        self.current_theme["effects"][effect_key] = value
        self.save_current_theme()
        self.notify_theme_change()

    def get_color(self, color_key, default="#000000"):
        """Obtener color del tema actual"""
        if self.current_theme and "colors" in self.current_theme:
            return self.current_theme["colors"].get(color_key, default)
        return default

    def get_font(self, font_key, default=("Arial", 10)):
        """Obtener fuente del tema actual"""
        if self.current_theme and "fonts" in self.current_theme:
            return self.current_theme["fonts"].get(font_key, default)
        return default

    def get_effect(self, effect_key, default=False):
        """Obtener efecto del tema actual"""
        if self.current_theme and "effects" in self.current_theme:
            return self.current_theme["effects"].get(effect_key, default)
        return default

    def generate_color_palette(self, base_color, count=5):
        """Generar paleta de colores desde un color base"""
        # Convertir hex a RGB
        rgb = self.hex_to_rgb(base_color)
        hsv = colorsys.rgb_to_hsv(rgb[0]/255, rgb[1]/255, rgb[2]/255)

        palette = []

        for i in range(count):
            # Variar saturación y brillo
            new_s = max(0, min(1, hsv[1] + (i - count//2) * 0.1))
            new_v = max(0, min(1, hsv[2] + (i - count//2) * 0.1))

            new_rgb = colorsys.hsv_to_rgb(hsv[0], new_s, new_v)
            hex_color = self.rgb_to_hex(int(new_rgb[0]*255), int(new_rgb[1]*255), int(new_rgb[2]*255))
            palette.append(hex_color)

        return palette

    def auto_generate_theme(self, primary_color, theme_type="dark"):
        """Generar tema automáticamente desde color primario"""
        rgb = self.hex_to_rgb(primary_color)
        hsv = colorsys.rgb_to_hsv(rgb[0]/255, rgb[1]/255, rgb[2]/255)

        if theme_type == "dark":
            bg_lightness = [0.1, 0.15, 0.2]
            fg_lightness = [0.9, 0.8, 0.6]
        else:
            bg_lightness = [0.95, 0.9, 0.85]
            fg_lightness = [0.1, 0.2, 0.4]

        # Generar colores de fondo
        bg_colors = []
        for lightness in bg_lightness:
            rgb = colorsys.hsv_to_rgb(hsv[0], 0.1, lightness)
            bg_colors.append(self.rgb_to_hex(int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255)))

        # Generar colores de texto
        fg_colors = []
        for lightness in fg_lightness:
            rgb = colorsys.hsv_to_rgb(hsv[0], 0.1, lightness)
            fg_colors.append(self.rgb_to_hex(int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255)))

        # Generar colores de acento
        accent_rgb = colorsys.hsv_to_rgb(hsv[0], hsv[1], hsv[2])
        accent_primary = self.rgb_to_hex(int(accent_rgb[0]*255), int(accent_rgb[1]*255), int(accent_rgb[2]*255))

        accent2_rgb = colorsys.hsv_to_rgb(hsv[0], hsv[1], max(0, hsv[2] - 0.1))
        accent_secondary = self.rgb_to_hex(int(accent2_rgb[0]*255), int(accent2_rgb[1]*255), int(accent2_rgb[2]*255))

        # Colores de estado
        success_rgb = colorsys.hsv_to_rgb(0.33, 0.7, 0.7)  # Verde
        warning_rgb = colorsys.hsv_to_rgb(0.16, 0.8, 0.9)  # Amarillo
        error_rgb = colorsys.hsv_to_rgb(0.0, 0.8, 0.8)     # Rojo
        info_rgb = colorsys.hsv_to_rgb(0.6, 0.7, 0.8)      # Azul

        auto_theme = {
            "name": f"Auto {theme_type.title()}",
            "type": theme_type,
            "colors": {
                "bg_primary": bg_colors[0],
                "bg_secondary": bg_colors[1],
                "bg_tertiary": bg_colors[2],
                "fg_primary": fg_colors[0],
                "fg_secondary": fg_colors[1],
                "fg_disabled": fg_colors[2],
                "accent_primary": accent_primary,
                "accent_secondary": accent_secondary,
                "success": self.rgb_to_hex(int(success_rgb[0]*255), int(success_rgb[1]*255), int(success_rgb[2]*255)),
                "warning": self.rgb_to_hex(int(warning_rgb[0]*255), int(warning_rgb[1]*255), int(warning_rgb[2]*255)),
                "error": self.rgb_to_hex(int(error_rgb[0]*255), int(error_rgb[1]*255), int(error_rgb[2]*255)),
                "info": self.rgb_to_hex(int(info_rgb[0]*255), int(info_rgb[1]*255), int(info_rgb[2]*255))
            },
            "fonts": {
                "default": ("Segoe UI", 10),
                "heading": ("Segoe UI", 14, "bold"),
                "code": ("Consolas", 10),
                "button": ("Segoe UI", 10)
            },
            "effects": {
                "shadow": True,
                "gradient": True,
                "blur": False,
                "transparency": 0.9
            }
        }

        return auto_theme

    def export_theme(self, theme_name, filepath):
        """Exportar tema a archivo"""
        theme = None

        if theme_name in self.predefined_themes:
            theme = self.predefined_themes[theme_name]
        elif theme_name in self.custom_themes:
            theme = self.custom_themes[theme_name]

        if theme:
            try:
                with open(filepath, 'w') as f:
                    json.dump(theme, f, indent=2)
                return True
            except Exception as e:
                print(f"Error exportando tema: {e}")

        return False

    def import_theme(self, filepath):
        """Importar tema desde archivo"""
        try:
            with open(filepath, 'r') as f:
                theme = json.load(f)

            # Validar estructura del tema
            if self.validate_theme(theme):
                theme_name = theme.get("name", os.path.splitext(os.path.basename(filepath))[0])
                self.custom_themes[theme_name] = theme
                self.save_custom_themes()
                return theme_name

        except Exception as e:
            print(f"Error importando tema: {e}")

        return None

    def validate_theme(self, theme):
        """Validar estructura de tema"""
        required_keys = ["name", "colors", "fonts"]

        for key in required_keys:
            if key not in theme:
                return False

        required_colors = ["bg_primary", "fg_primary", "accent_primary"]
        for color in required_colors:
            if color not in theme["colors"]:
                return False

        return True

    def get_theme_preview(self, theme_data):
        """Generar vista previa del tema"""
        preview = {
            "colors": [],
            "sample_text": "Sample Text",
            "background": theme_data["colors"].get("bg_primary", "#000000"),
            "foreground": theme_data["colors"].get("fg_primary", "#ffffff"),
            "accent": theme_data["colors"].get("accent_primary", "#0078d4")
        }

        # Extraer colores principales
        for key, color in theme_data["colors"].items():
            preview["colors"].append({"name": key, "color": color})

        return preview

    def register_theme_callback(self, callback):
        """Registrar callback para cambios de tema"""
        self.theme_callbacks.append(callback)

    def notify_theme_change(self):
        """Notificar cambio de tema a todos los callbacks"""
        for callback in self.theme_callbacks:
            try:
                callback(self.current_theme)
            except Exception as e:
                print(f"Error en callback de tema: {e}")

    def hex_to_rgb(self, hex_color):
        """Convertir color hex a RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def rgb_to_hex(self, r, g, b):
        """Convertir RGB a hex"""
        return f"#{r:02x}{g:02x}{b:02x}"

    def darken_color(self, hex_color, factor=0.8):
        """Oscurecer color"""
        rgb = self.hex_to_rgb(hex_color)
        darkened = tuple(max(0, int(c * factor)) for c in rgb)
        return self.rgb_to_hex(*darkened)

    def lighten_color(self, hex_color, factor=1.2):
        """Aclarar color"""
        rgb = self.hex_to_rgb(hex_color)
        lightened = tuple(min(255, int(c * factor)) for c in rgb)
        return self.rgb_to_hex(*lightened)

    def get_all_themes(self):
        """Obtener todos los temas disponibles"""
        all_themes = {}
        all_themes.update(self.predefined_themes)
        all_themes.update(self.custom_themes)
        return all_themes


class ThemeInterface:
    def __init__(self, parent_window):
        self.parent = parent_window
        self.theme_system = ThemeSystem()

        # Variables de UI
        self.preview_widgets = []
        self.color_buttons = {}
        self.font_vars = {}
        self.effect_vars = {}

        self.create_interface()
        self.load_theme_list()

    def create_interface(self):
        """Crear interfaz del sistema de temas"""
        # Frame principal
        theme_frame = ttk.LabelFrame(self.parent, text="🎨 Sistema de Temas Personalizables", padding="10")
        theme_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Crear notebook para pestañas
        self.notebook = ttk.Notebook(theme_frame)
        self.notebook.pack(fill="both", expand=True)

        # Pestañas
        self.create_themes_tab()
        self.create_customize_tab()
        self.create_create_tab()
        self.create_import_export_tab()

    def create_themes_tab(self):
        """Crear pestaña de selección de temas"""
        themes_tab = ttk.Frame(self.notebook)
        self.notebook.add(themes_tab, text="🎭 Temas")

        # Lista de temas
        list_frame = ttk.LabelFrame(themes_tab, text="Temas Disponibles", padding="10")
        list_frame.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        # Filtros
        filter_frame = ttk.Frame(list_frame)
        filter_frame.pack(fill="x", pady=5)

        ttk.Label(filter_frame, text="Filtrar:").pack(side="left")
        self.filter_var = tk.StringVar()
        filter_entry = ttk.Entry(filter_frame, textvariable=self.filter_var)
        filter_entry.pack(side="left", fill="x", expand=True, padx=5)
        filter_entry.bind('<KeyRelease>', self.filter_themes)

        self.type_filter = ttk.Combobox(filter_frame, values=["Todos", "dark", "light", "custom", "special"])
        self.type_filter.pack(side="right")
        self.type_filter.set("Todos")
        self.type_filter.bind('<<ComboboxSelected>>', self.filter_themes)

        # Lista de temas
        self.themes_listbox = tk.Listbox(list_frame, font=("Arial", 11))
        themes_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.themes_listbox.yview)
        self.themes_listbox.configure(yscrollcommand=themes_scroll.set)

        self.themes_listbox.pack(side="left", fill="both", expand=True)
        themes_scroll.pack(side="right", fill="y")

        self.themes_listbox.bind('<<ListboxSelect>>', self.on_theme_select)
        self.themes_listbox.bind('<Double-1>', self.apply_selected_theme)

        # Botones de acción
        action_frame = ttk.Frame(list_frame)
        action_frame.pack(fill="x", pady=5)

        ttk.Button(action_frame, text="✅ Aplicar", command=self.apply_selected_theme).pack(side="left", padx=2)
        ttk.Button(action_frame, text="👁️ Vista Previa", command=self.preview_theme).pack(side="left", padx=2)
        ttk.Button(action_frame, text="🗑️ Eliminar", command=self.delete_theme).pack(side="left", padx=2)

        # Vista previa
        preview_frame = ttk.LabelFrame(themes_tab, text="Vista Previa", padding="10")
        preview_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)

        self.create_preview_area(preview_frame)

    def create_customize_tab(self):
        """Crear pestaña de personalización"""
        customize_tab = ttk.Frame(self.notebook)
        self.notebook.add(customize_tab, text="🎨 Personalizar")

        # Scroll para el contenido
        canvas = tk.Canvas(customize_tab)
        scrollbar = ttk.Scrollbar(customize_tab, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Sección de colores
        colors_frame = ttk.LabelFrame(scrollable_frame, text="🌈 Colores", padding="10")
        colors_frame.pack(fill="x", padx=5, pady=5)

        self.create_color_controls(colors_frame)

        # Sección de fuentes
        fonts_frame = ttk.LabelFrame(scrollable_frame, text="🔤 Fuentes", padding="10")
        fonts_frame.pack(fill="x", padx=5, pady=5)

        self.create_font_controls(fonts_frame)

        # Sección de efectos
        effects_frame = ttk.LabelFrame(scrollable_frame, text="✨ Efectos", padding="10")
        effects_frame.pack(fill="x", padx=5, pady=5)

        self.create_effects_controls(effects_frame)

        # Botones de acción
        action_frame = ttk.Frame(scrollable_frame)
        action_frame.pack(fill="x", pady=10)

        ttk.Button(action_frame, text="💾 Guardar Cambios", command=self.save_current_customizations).pack(side="left", padx=5)
        ttk.Button(action_frame, text="🔄 Restablecer", command=self.reset_customizations).pack(side="left", padx=5)
        ttk.Button(action_frame, text="👁️ Vista Previa", command=self.preview_customizations).pack(side="left", padx=5)

    def create_create_tab(self):
        """Crear pestaña de creación de temas"""
        create_tab = ttk.Frame(self.notebook)
        self.notebook.add(create_tab, text="🎭 Crear")

        # Información del tema
        info_frame = ttk.LabelFrame(create_tab, text="📝 Información del Tema", padding="10")
        info_frame.pack(fill="x", padx=5, pady=5)

        # Nombre del tema
        name_frame = ttk.Frame(info_frame)
        name_frame.pack(fill="x", pady=2)

        ttk.Label(name_frame, text="Nombre:").pack(side="left")
        self.theme_name_var = tk.StringVar()
        ttk.Entry(name_frame, textvariable=self.theme_name_var, width=30).pack(side="left", padx=5)

        # Tipo de tema
        type_frame = ttk.Frame(info_frame)
        type_frame.pack(fill="x", pady=2)

        ttk.Label(type_frame, text="Tipo:").pack(side="left")
        self.theme_type_var = tk.StringVar(value="custom")
        ttk.Combobox(type_frame, textvariable=self.theme_type_var,
                    values=["dark", "light", "custom", "special"], width=20).pack(side="left", padx=5)

        # Basado en tema existente
        base_frame = ttk.Frame(info_frame)
        base_frame.pack(fill="x", pady=2)

        ttk.Label(base_frame, text="Basado en:").pack(side="left")
        self.base_theme_var = tk.StringVar()
        self.base_theme_combo = ttk.Combobox(base_frame, textvariable=self.base_theme_var, width=20)
        self.base_theme_combo.pack(side="left", padx=5)

        # Generación automática
        auto_frame = ttk.LabelFrame(create_tab, text="🤖 Generación Automática", padding="10")
        auto_frame.pack(fill="x", padx=5, pady=5)

        auto_color_frame = ttk.Frame(auto_frame)
        auto_color_frame.pack(fill="x", pady=5)

        ttk.Label(auto_color_frame, text="Color Principal:").pack(side="left")
        self.auto_color_button = tk.Button(auto_color_frame, width=10, height=1,
                                          command=self.choose_auto_color)
        self.auto_color_button.pack(side="left", padx=5)

        ttk.Button(auto_color_frame, text="🎨 Generar Tema", command=self.generate_auto_theme).pack(side="left", padx=10)

        # Paleta de colores
        palette_frame = ttk.LabelFrame(create_tab, text="🎨 Paleta de Colores", padding="10")
        palette_frame.pack(fill="both", expand=True, padx=5, pady=5)

        self.palette_frame = ttk.Frame(palette_frame)
        self.palette_frame.pack(fill="both", expand=True)

        # Botones de acción
        create_action_frame = ttk.Frame(create_tab)
        create_action_frame.pack(fill="x", pady=5)

        ttk.Button(create_action_frame, text="🎭 Crear Tema", command=self.create_new_theme).pack(side="left", padx=5)
        ttk.Button(create_action_frame, text="🎨 Generar Paleta", command=self.generate_color_palette).pack(side="left", padx=5)

    def create_import_export_tab(self):
        """Crear pestaña de importar/exportar"""
        import_export_tab = ttk.Frame(self.notebook)
        self.notebook.add(import_export_tab, text="📤 Import/Export")

        # Exportar
        export_frame = ttk.LabelFrame(import_export_tab, text="📤 Exportar Temas", padding="10")
        export_frame.pack(fill="x", padx=5, pady=5)

        export_list_frame = ttk.Frame(export_frame)
        export_list_frame.pack(fill="x", pady=5)

        ttk.Label(export_list_frame, text="Tema a exportar:").pack(side="left")
        self.export_theme_var = tk.StringVar()
        self.export_combo = ttk.Combobox(export_list_frame, textvariable=self.export_theme_var, width=30)
        self.export_combo.pack(side="left", padx=5)

        ttk.Button(export_list_frame, text="📤 Exportar", command=self.export_theme).pack(side="right")

        # Importar
        import_frame = ttk.LabelFrame(import_export_tab, text="📥 Importar Temas", padding="10")
        import_frame.pack(fill="x", padx=5, pady=5)

        import_controls = ttk.Frame(import_frame)
        import_controls.pack(fill="x", pady=5)

        ttk.Button(import_controls, text="📂 Seleccionar Archivo", command=self.import_theme).pack(side="left", padx=5)
        ttk.Button(import_controls, text="🌐 Descargar Online", command=self.download_online_themes).pack(side="left", padx=5)

        # Compartir
        share_frame = ttk.LabelFrame(import_export_tab, text="🌐 Compartir Temas", padding="10")
        share_frame.pack(fill="x", padx=5, pady=5)

        share_controls = ttk.Frame(share_frame)
        share_controls.pack(fill="x", pady=5)

        ttk.Button(share_controls, text="🔗 Generar Enlace", command=self.generate_share_link).pack(side="left", padx=5)
        ttk.Button(share_controls, text="📱 Código QR", command=self.generate_qr_code).pack(side="left", padx=5)

        # Log de actividades
        log_frame = ttk.LabelFrame(import_export_tab, text="📋 Registro de Actividades", padding="10")
        log_frame.pack(fill="both", expand=True, padx=5, pady=5)

        self.log_text = tk.Text(log_frame, height=10)
        log_scroll = ttk.Scrollbar(log_frame, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scroll.set)

        self.log_text.pack(side="left", fill="both", expand=True)
        log_scroll.pack(side="right", fill="y")

    def create_preview_area(self, parent):
        """Crear área de vista previa"""
        # Información del tema
        info_frame = ttk.Frame(parent)
        info_frame.pack(fill="x", pady=5)

        self.preview_name_label = ttk.Label(info_frame, text="", font=("Arial", 12, "bold"))
        self.preview_name_label.pack(anchor="w")

        self.preview_type_label = ttk.Label(info_frame, text="")
        self.preview_type_label.pack(anchor="w")

        # Muestra de colores
        colors_preview_frame = ttk.LabelFrame(parent, text="Colores", padding="5")
        colors_preview_frame.pack(fill="x", pady=5)

        self.color_samples_frame = ttk.Frame(colors_preview_frame)
        self.color_samples_frame.pack(fill="x")

        # Muestra de interfaz
        ui_preview_frame = ttk.LabelFrame(parent, text="Vista Previa de Interfaz", padding="5")
        ui_preview_frame.pack(fill="both", expand=True, pady=5)

        self.create_ui_preview(ui_preview_frame)

    def create_ui_preview(self, parent):
        """Crear vista previa de interfaz"""
        # Simular elementos de interfaz
        self.preview_bg = tk.Frame(parent, bg="#1e1e1e")
        self.preview_bg.pack(fill="both", expand=True, padx=5, pady=5)

        # Título
        self.preview_title = tk.Label(self.preview_bg, text="🎵 Audio Learning App",
                                     bg="#1e1e1e", fg="#ffffff", font=("Arial", 14, "bold"))
        self.preview_title.pack(pady=10)

        # Botones
        buttons_frame = tk.Frame(self.preview_bg, bg="#1e1e1e")
        buttons_frame.pack(pady=5)

        self.preview_btn1 = tk.Button(buttons_frame, text="▶️ Play", bg="#0078d4", fg="white")
        self.preview_btn1.pack(side="left", padx=5)

        self.preview_btn2 = tk.Button(buttons_frame, text="⏸️ Pause", bg="#2d2d2d", fg="#cccccc")
        self.preview_btn2.pack(side="left", padx=5)

        # Texto
        self.preview_text = tk.Label(self.preview_bg, text="Texto de ejemplo para vista previa",
                                    bg="#1e1e1e", fg="#cccccc")
        self.preview_text.pack(pady=10)

        # Barra de progreso simulada
        progress_frame = tk.Frame(self.preview_bg, bg="#1e1e1e")
        progress_frame.pack(fill="x", padx=20, pady=5)

        self.preview_progress = tk.Frame(progress_frame, bg="#0078d4", height=5)
        self.preview_progress.pack(side="left", fill="x", expand=True)

        # Hacer que los widgets de preview sean referencias para actualización
        self.preview_widgets = [
            self.preview_bg, self.preview_title, self.preview_btn1,
            self.preview_btn2, self.preview_text, self.preview_progress
        ]

    def create_color_controls(self, parent):
        """Crear controles de color"""
        color_keys = [
            ("Fondo Principal", "bg_primary"),
            ("Fondo Secundario", "bg_secondary"),
            ("Fondo Terciario", "bg_tertiary"),
            ("Texto Principal", "fg_primary"),
            ("Texto Secundario", "fg_secondary"),
            ("Texto Deshabilitado", "fg_disabled"),
            ("Acento Principal", "accent_primary"),
            ("Acento Secundario", "accent_secondary"),
            ("Éxito", "success"),
            ("Advertencia", "warning"),
            ("Error", "error"),
            ("Información", "info")
        ]

        for i, (label, key) in enumerate(color_keys):
            row = i // 3
            col = i % 3

            color_frame = ttk.Frame(parent)
            color_frame.grid(row=row, column=col, padx=5, pady=2, sticky="w")

            ttk.Label(color_frame, text=label + ":").pack(anchor="w")

            color_button = tk.Button(color_frame, width=15, height=1,
                                   command=lambda k=key: self.choose_color(k))
            color_button.pack(pady=2)

            self.color_buttons[key] = color_button

    def create_font_controls(self, parent):
        """Crear controles de fuente"""
        font_keys = [
            ("Por Defecto", "default"),
            ("Títulos", "heading"),
            ("Código", "code"),
            ("Botones", "button")
        ]

        for label, key in font_keys:
            font_frame = ttk.Frame(parent)
            font_frame.pack(fill="x", pady=2)

            ttk.Label(font_frame, text=label + ":").pack(side="left", padx=(0, 10))

            # Font family
            font_family_var = tk.StringVar()
            self.font_vars[f"{key}_family"] = font_family_var
            font_combo = ttk.Combobox(font_frame, textvariable=font_family_var,
                                    values=["Arial", "Segoe UI", "Calibri", "Verdana", "Georgia", "Courier New"])
            font_combo.pack(side="left", padx=2)

            # Font size
            font_size_var = tk.StringVar()
            self.font_vars[f"{key}_size"] = font_size_var
            size_spin = tk.Spinbox(font_frame, textvariable=font_size_var, from_=8, to=24, width=5)
            size_spin.pack(side="left", padx=2)

            # Font style
            font_style_var = tk.StringVar()
            self.font_vars[f"{key}_style"] = font_style_var
            style_combo = ttk.Combobox(font_frame, textvariable=font_style_var,
                                     values=["normal", "bold", "italic", "bold italic"], width=10)
            style_combo.pack(side="left", padx=2)

    def create_effects_controls(self, parent):
        """Crear controles de efectos"""
        effects = [
            ("Sombras", "shadow"),
            ("Gradientes", "gradient"),
            ("Desenfoque", "blur")
        ]

        for label, key in effects:
            effect_var = tk.BooleanVar()
            self.effect_vars[key] = effect_var

            ttk.Checkbutton(parent, text=label, variable=effect_var).pack(anchor="w", pady=2)

        # Transparencia
        transparency_frame = ttk.Frame(parent)
        transparency_frame.pack(fill="x", pady=5)

        ttk.Label(transparency_frame, text="Transparencia:").pack(side="left")
        self.transparency_var = tk.DoubleVar(value=1.0)
        self.effect_vars["transparency"] = self.transparency_var

        transparency_scale = ttk.Scale(transparency_frame, from_=0.5, to=1.0,
                                     variable=self.transparency_var, orient="horizontal")
        transparency_scale.pack(side="left", fill="x", expand=True, padx=5)

        transparency_label = ttk.Label(transparency_frame, text="100%")
        transparency_label.pack(side="right")

        def update_transparency_label(val):
            transparency_label.config(text=f"{int(float(val)*100)}%")

        transparency_scale.configure(command=update_transparency_label)

    def load_theme_list(self):
        """Cargar lista de temas"""
        self.themes_listbox.delete(0, tk.END)

        all_themes = self.theme_system.get_all_themes()

        for theme_name, theme_data in all_themes.items():
            theme_type = theme_data.get("type", "unknown")
            display_text = f"{theme_name} [{theme_type}]"
            self.themes_listbox.insert(tk.END, display_text)

        # Actualizar combo de exportación
        if hasattr(self, 'export_combo'):
            self.export_combo['values'] = list(all_themes.keys())

        # Actualizar combo de tema base
        if hasattr(self, 'base_theme_combo'):
            self.base_theme_combo['values'] = list(all_themes.keys())

    def filter_themes(self, event=None):
        """Filtrar temas por texto y tipo"""
        filter_text = self.filter_var.get().lower()
        type_filter = self.type_filter.get()

        self.themes_listbox.delete(0, tk.END)

        all_themes = self.theme_system.get_all_themes()

        for theme_name, theme_data in all_themes.items():
            theme_type = theme_data.get("type", "unknown")

            # Filtrar por tipo
            if type_filter != "Todos" and theme_type != type_filter:
                continue

            # Filtrar por texto
            if filter_text and filter_text not in theme_name.lower():
                continue

            display_text = f"{theme_name} [{theme_type}]"
            self.themes_listbox.insert(tk.END, display_text)

    def on_theme_select(self, event):
        """Manejar selección de tema"""
        selection = self.themes_listbox.curselection()
        if selection:
            theme_text = self.themes_listbox.get(selection[0])
            theme_name = theme_text.split(" [")[0]

            all_themes = self.theme_system.get_all_themes()
            if theme_name in all_themes:
                self.update_preview(all_themes[theme_name])

    def update_preview(self, theme_data):
        """Actualizar vista previa"""
        # Actualizar información
        self.preview_name_label.config(text=theme_data.get("name", "Sin nombre"))
        self.preview_type_label.config(text=f"Tipo: {theme_data.get('type', 'unknown')}")

        # Actualizar muestra de colores
        for widget in self.color_samples_frame.winfo_children():
            widget.destroy()

        colors = theme_data.get("colors", {})
        col = 0
        for color_name, color_value in colors.items():
            color_frame = tk.Frame(self.color_samples_frame)
            color_frame.grid(row=col//4, column=col%4, padx=2, pady=2)

            color_sample = tk.Frame(color_frame, bg=color_value, width=30, height=20)
            color_sample.pack()

            color_label = tk.Label(color_frame, text=color_name, font=("Arial", 8))
            color_label.pack()

            col += 1

        # Actualizar vista previa de interfaz
        self.update_ui_preview(theme_data)

    def update_ui_preview(self, theme_data):
        """Actualizar vista previa de interfaz"""
        colors = theme_data.get("colors", {})

        # Actualizar colores de fondo
        bg_primary = colors.get("bg_primary", "#1e1e1e")
        bg_secondary = colors.get("bg_secondary", "#2d2d2d")
        fg_primary = colors.get("fg_primary", "#ffffff")
        fg_secondary = colors.get("fg_secondary", "#cccccc")
        accent_primary = colors.get("accent_primary", "#0078d4")

        self.preview_bg.config(bg=bg_primary)
        self.preview_title.config(bg=bg_primary, fg=fg_primary)
        self.preview_btn1.config(bg=accent_primary, fg=fg_primary)
        self.preview_btn2.config(bg=bg_secondary, fg=fg_secondary)
        self.preview_text.config(bg=bg_primary, fg=fg_secondary)
        self.preview_progress.config(bg=accent_primary)

    def apply_selected_theme(self):
        """Aplicar tema seleccionado"""
        selection = self.themes_listbox.curselection()
        if selection:
            theme_text = self.themes_listbox.get(selection[0])
            theme_name = theme_text.split(" [")[0]

            if self.theme_system.apply_theme(theme_name):
                self.log_activity(f"✅ Tema aplicado: {theme_name}")
                messagebox.showinfo("Éxito", f"Tema '{theme_name}' aplicado correctamente")
            else:
                self.log_activity(f"❌ Error aplicando tema: {theme_name}")
                messagebox.showerror("Error", f"No se pudo aplicar el tema '{theme_name}'")

    def preview_theme(self):
        """Vista previa temporal del tema"""
        selection = self.themes_listbox.curselection()
        if selection:
            theme_text = self.themes_listbox.get(selection[0])
            theme_name = theme_text.split(" [")[0]

            self.log_activity(f"👁️ Vista previa: {theme_name}")

    def delete_theme(self):
        """Eliminar tema personalizado"""
        selection = self.themes_listbox.curselection()
        if selection:
            theme_text = self.themes_listbox.get(selection[0])
            theme_name = theme_text.split(" [")[0]

            # Solo permitir eliminar temas personalizados
            if theme_name in self.theme_system.custom_themes:
                if messagebox.askyesno("Confirmar", f"¿Eliminar el tema '{theme_name}'?"):
                    del self.theme_system.custom_themes[theme_name]
                    self.theme_system.save_custom_themes()
                    self.load_theme_list()
                    self.log_activity(f"🗑️ Tema eliminado: {theme_name}")
            else:
                messagebox.showwarning("Advertencia", "Solo se pueden eliminar temas personalizados")

    def choose_color(self, color_key):
        """Seleccionar color"""
        current_color = self.theme_system.get_color(color_key)
        color = colorchooser.askcolor(color=current_color)[1]

        if color:
            self.color_buttons[color_key].config(bg=color)
            self.theme_system.modify_theme_color(color_key, color)

    def choose_auto_color(self):
        """Seleccionar color para generación automática"""
        color = colorchooser.askcolor()[1]
        if color:
            self.auto_color_button.config(bg=color)
            self.auto_color = color

    def generate_auto_theme(self):
        """Generar tema automáticamente"""
        if hasattr(self, 'auto_color'):
            theme_type = self.theme_type_var.get()
            auto_theme = self.theme_system.auto_generate_theme(self.auto_color, theme_type)

            # Mostrar vista previa
            self.update_preview(auto_theme)
            self.log_activity(f"🤖 Tema automático generado con color {self.auto_color}")
        else:
            messagebox.showwarning("Advertencia", "Selecciona un color principal primero")

    def generate_color_palette(self):
        """Generar paleta de colores"""
        if hasattr(self, 'auto_color'):
            palette = self.theme_system.generate_color_palette(self.auto_color, 8)

            # Limpiar paleta anterior
            for widget in self.palette_frame.winfo_children():
                widget.destroy()

            # Mostrar nueva paleta
            for i, color in enumerate(palette):
                color_frame = tk.Frame(self.palette_frame)
                color_frame.grid(row=i//4, column=i%4, padx=5, pady=5)

                color_sample = tk.Button(color_frame, bg=color, width=8, height=2,
                                       command=lambda c=color: self.use_palette_color(c))
                color_sample.pack()

                color_label = tk.Label(color_frame, text=color, font=("Arial", 8))
                color_label.pack()

            self.log_activity(f"🎨 Paleta generada con {len(palette)} colores")
        else:
            messagebox.showwarning("Advertencia", "Selecciona un color principal primero")

    def use_palette_color(self, color):
        """Usar color de la paleta"""
        # Aquí se podría implementar lógica para asignar automáticamente
        # el color a diferentes elementos según su posición en la paleta
        self.auto_color = color
        self.auto_color_button.config(bg=color)

    def create_new_theme(self):
        """Crear nuevo tema"""
        theme_name = self.theme_name_var.get().strip()

        if not theme_name:
            messagebox.showwarning("Advertencia", "Ingresa un nombre para el tema")
            return

        base_theme = self.base_theme_var.get()
        new_theme = self.theme_system.create_custom_theme(theme_name, base_theme)

        if new_theme:
            self.load_theme_list()
            self.log_activity(f"🎭 Nuevo tema creado: {theme_name}")
            messagebox.showinfo("Éxito", f"Tema '{theme_name}' creado correctamente")
        else:
            self.log_activity(f"❌ Error creando tema: {theme_name}")
            messagebox.showerror("Error", "No se pudo crear el tema")

    def save_current_customizations(self):
        """Guardar personalizaciones actuales"""
        # Aplicar cambios de fuentes
        for key, var in self.font_vars.items():
            if "family" in key:
                font_key = key.replace("_family", "")
                family = var.get()
                size_var = self.font_vars.get(f"{font_key}_size")
                style_var = self.font_vars.get(f"{font_key}_style")

                if size_var and style_var:
                    size = int(size_var.get()) if size_var.get().isdigit() else 10
                    style = style_var.get()

                    if style == "normal":
                        font = (family, size)
                    else:
                        font = (family, size, style)

                    self.theme_system.modify_theme_font(font_key, font)

        # Aplicar cambios de efectos
        for key, var in self.effect_vars.items():
            if key == "transparency":
                value = var.get()
            else:
                value = var.get()

            self.theme_system.modify_theme_effect(key, value)

        self.log_activity("💾 Personalizaciones guardadas")
        messagebox.showinfo("Éxito", "Personalizaciones guardadas correctamente")

    def reset_customizations(self):
        """Restablecer personalizaciones"""
        if messagebox.askyesno("Confirmar", "¿Restablecer todas las personalizaciones?"):
            # Recargar tema actual
            self.theme_system.load_current_theme()
            self.load_customization_values()
            self.log_activity("🔄 Personalizaciones restablecidas")

    def preview_customizations(self):
        """Vista previa de personalizaciones"""
        # Aplicar temporalmente las personalizaciones
        self.save_current_customizations()
        self.log_activity("👁️ Vista previa de personalizaciones")

    def load_customization_values(self):
        """Cargar valores de personalización"""
        current_theme = self.theme_system.current_theme

        # Cargar colores
        colors = current_theme.get("colors", {})
        for key, button in self.color_buttons.items():
            color = colors.get(key, "#000000")
            button.config(bg=color)

        # Cargar fuentes
        fonts = current_theme.get("fonts", {})
        for font_key, font_data in fonts.items():
            if isinstance(font_data, tuple):
                family = font_data[0] if len(font_data) > 0 else "Arial"
                size = font_data[1] if len(font_data) > 1 else 10
                style = font_data[2] if len(font_data) > 2 else "normal"

                family_var = self.font_vars.get(f"{font_key}_family")
                size_var = self.font_vars.get(f"{font_key}_size")
                style_var = self.font_vars.get(f"{font_key}_style")

                if family_var:
                    family_var.set(family)
                if size_var:
                    size_var.set(str(size))
                if style_var:
                    style_var.set(style)

        # Cargar efectos
        effects = current_theme.get("effects", {})
        for key, var in self.effect_vars.items():
            value = effects.get(key, False if key != "transparency" else 1.0)
            var.set(value)

    def export_theme(self):
        """Exportar tema"""
        theme_name = self.export_theme_var.get()

        if not theme_name:
            messagebox.showwarning("Advertencia", "Selecciona un tema para exportar")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Exportar tema"
        )

        if filepath:
            if self.theme_system.export_theme(theme_name, filepath):
                self.log_activity(f"📤 Tema exportado: {theme_name} -> {filepath}")
                messagebox.showinfo("Éxito", f"Tema exportado a: {filepath}")
            else:
                self.log_activity(f"❌ Error exportando: {theme_name}")
                messagebox.showerror("Error", "No se pudo exportar el tema")

    def import_theme(self):
        """Importar tema"""
        filepath = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Importar tema"
        )

        if filepath:
            theme_name = self.theme_system.import_theme(filepath)

            if theme_name:
                self.load_theme_list()
                self.log_activity(f"📥 Tema importado: {theme_name} <- {filepath}")
                messagebox.showinfo("Éxito", f"Tema '{theme_name}' importado correctamente")
            else:
                self.log_activity(f"❌ Error importando: {filepath}")
                messagebox.showerror("Error", "No se pudo importar el tema")

    def download_online_themes(self):
        """Descargar temas online"""
        # Placeholder para funcionalidad futura
        self.log_activity("🌐 Función de descarga online en desarrollo")
        messagebox.showinfo("Información", "Función de descarga online próximamente")

    def generate_share_link(self):
        """Generar enlace para compartir"""
        # Placeholder para funcionalidad futura
        self.log_activity("🔗 Función de compartir en desarrollo")
        messagebox.showinfo("Información", "Función de compartir próximamente")

    def generate_qr_code(self):
        """Generar código QR"""
        # Placeholder para funcionalidad futura
        self.log_activity("📱 Función de código QR en desarrollo")
        messagebox.showinfo("Información", "Función de código QR próximamente")

    def log_activity(self, message):
        """Registrar actividad"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"

        if hasattr(self, 'log_text'):
            self.log_text.insert(tk.END, log_message)
            self.log_text.see(tk.END)

        print(log_message.strip())


if __name__ == "__main__":
    # Demo de la interfaz
    root = tk.Tk()
    root.title("Sistema de Temas Personalizables")
    root.geometry("1000x700")

    theme_interface = ThemeInterface(root)

    # Cargar valores iniciales
    theme_interface.load_customization_values()

    def on_closing():
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()