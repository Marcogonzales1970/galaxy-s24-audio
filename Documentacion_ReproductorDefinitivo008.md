# 🎵 REPRODUCTOR DEFINITIVO 008 - DOCUMENTACIÓN COMPLETA

## 📋 INFORMACIÓN GENERAL

**Archivo:** `ReproductorDefinitivo008.py`
**Versión:** 008 - Con Organización de Archivos y Tiempos Completos
**Propósito:** Reproductor de audio especializado para aprendizaje de idiomas con repeticiones automáticas
**Plataforma:** Windows
**Lenguaje:** Python 3.x

---

## 🎯 FUNCIONALIDADES PRINCIPALES

### ✅ Características Implementadas

1. **SEGMENTACIÓN FÍSICA DE AUDIO**
   - Divide el audio WAV en segmentos físicos reales
   - Cada segmento es un archivo WAV independiente
   - Progresión real entre segmentos (sin retorno al inicio)

2. **SISTEMA DE REPETICIONES**
   - Configurable: cada X segundos, repetir Y veces
   - Primera reproducción a velocidad normal
   - Repeticiones a velocidad más lenta para mejor comprensión

3. **CONTROL DE VELOCIDADES INDEPENDIENTES**
   - Velocidad normal: configurable (por defecto 1.0x)
   - Velocidad repeticiones: configurable (por defecto 0.75x)
   - Aplicación automática según el tipo de reproducción

4. **DESCARGA E INTEGRACIÓN DE YOUTUBE**
   - Descarga directa desde URLs de YouTube
   - Conversión automática a formato WAV
   - Integración con ffmpeg específico en ruta fija

5. **ORGANIZACIÓN AUTOMÁTICA DE ARCHIVOS**
   - **AudiosYouTube/**: Archivos descargados de YouTube organizados por fecha y título
   - **SegmentosTemp/**: Archivos temporales de segmentación
   - Limpieza automática de archivos temporales

6. **INFORMACIÓN DE TIEMPO COMPLETA**
   - Tiempo actual/total del segmento actual
   - Tiempo transcurrido/total del audio completo
   - Contador de repeticiones en tiempo real
   - Indicador de velocidad actual

7. **INTERFAZ GRÁFICA COMPLETA**
   - Diseño vertical optimizado (480x900)
   - Tema oscuro con colores organizados
   - Scroll automático para contenido extenso
   - Botones organizados por funcionalidad

---

## 🔧 REQUISITOS TÉCNICOS

### Dependencias de Python
```bash
pip install pygame
pip install yt-dlp
```

### Dependencias del Sistema
- **ffmpeg**: Requerido en `C:\ffmpeg\bin\ffmpeg.exe`
- **Windows**: Requerido para funcionalidades específicas de la plataforma

### Formatos Soportados
- **ENTRADA**: Solo archivos WAV
- **DESCARGA**: YouTube (conversión automática a WAV)
- **SALIDA**: Archivos WAV segmentados

---

## 📦 INSTALACIÓN COMPLETA DE PROGRAMAS NECESARIOS

### 1. PYTHON (Requerido)
- **Dónde obtenerlo**: https://python.org/downloads/
- **Versión requerida**: Python 3.8 o superior
- **Instalación**:
  1. Descargar Python desde la página oficial
  2. Durante la instalación, marcar "Add Python to PATH"
  3. Verificar instalación: `python --version`

### 2. PYGAME (Dependencia de Python)
- **Para qué sirve**: Reproducción y control de audio
- **Instalación**:
```bash
pip install pygame
```
- **Verificar**: Ejecutar `python -c "import pygame; print('pygame OK')"`

### 3. YT-DLP (Dependencia de Python)
- **Para qué sirve**: Descarga de audio desde YouTube
- **Instalación**:
```bash
pip install yt-dlp
```
- **Verificar**: Ejecutar `yt-dlp --version`

### 4. FFMPEG (Programa Externo)
- **Para qué sirve**: Conversión de formatos de video/audio
- **Dónde obtenerlo**: https://ffmpeg.org/download.html
- **Instalación paso a paso**:
  1. Ir a https://ffmpeg.org/download.html
  2. Seleccionar "Windows"
  3. Descargar "Windows builds by BtbN"
  4. Extraer el archivo ZIP
  5. Copiar la carpeta extraída a `C:\ffmpeg\`
  6. Verificar que existe: `C:\ffmpeg\bin\ffmpeg.exe`

#### Instalación Detallada de FFMPEG:
```
PASO 1: Descargar
- Ir a: https://github.com/BtbN/FFmpeg-Builds/releases
- Descargar: ffmpeg-master-latest-win64-gpl.zip

PASO 2: Extraer
- Extraer el archivo ZIP
- Renombrar la carpeta extraída a "ffmpeg"

PASO 3: Instalar
- Mover la carpeta "ffmpeg" a C:\
- La ruta final debe ser: C:\ffmpeg\bin\ffmpeg.exe

PASO 4: Verificar
- Abrir CMD (Windows + R, escribir "cmd")
- Ejecutar: C:\ffmpeg\bin\ffmpeg.exe -version
```

### 5. PYWIN32 (Opcional - Para síntesis de voz)
- **Para qué sirve**: Síntesis de voz en Windows (GenerarAudioConfirmacion.py)
- **Instalación**:
```bash
pip install pywin32
```

---

## 🚀 INSTALACIÓN AUTOMÁTICA

### Opción A: Usar el Instalador Incluido
```bash
# Ejecutar el instalador automático
INSTALADOR_ReproductorDefinitivo008.bat
```

### Opción B: Instalación Manual Paso a Paso
```bash
# 1. Verificar Python
python --version

# 2. Instalar dependencias de Python
pip install pygame yt-dlp

# 3. Descargar e instalar ffmpeg manualmente
# (seguir pasos detallados arriba)

# 4. Verificar instalación
python -c "import pygame; print('pygame OK')"
yt-dlp --version
C:\ffmpeg\bin\ffmpeg.exe -version

# 5. Ejecutar el reproductor
python ReproductorDefinitivo008.py
```

---

## ⚙️ CONFIGURACIÓN DEL SISTEMA

### Variables de Entorno (Opcional)
Si quieres usar ffmpeg desde cualquier lugar:
1. Ir a "Variables de entorno del sistema"
2. Agregar `C:\ffmpeg\bin` a la variable PATH
3. Reiniciar el CMD
4. Ahora puedes usar `ffmpeg` en lugar de `C:\ffmpeg\bin\ffmpeg.exe`

### Verificación Completa del Sistema
```bash
# Ejecutar script de verificación
python verificar_sistema.py
```

---

## 📁 ESTRUCTURA DE ARCHIVOS

```
Carpeta del Proyecto/
├── ReproductorDefinitivo008.py     # Archivo principal
├── AudiosYouTube/                  # Archivos descargados (creado automáticamente)
│   └── YYYYMMDD_HHMMSS_titulo_id.wav
└── SegmentosTemp/                  # Archivos temporales (creado automáticamente)
    ├── seg_normal_1.wav            # Segmentos velocidad normal
    └── seg_lento_1.wav             # Segmentos velocidad lenta
```

---

## 🎮 GUÍA DE USO

### 1. INSTALACIÓN Y CONFIGURACIÓN
```bash
# Instalar dependencias
pip install pygame yt-dlp

# Verificar ffmpeg en:
C:\ffmpeg\bin\ffmpeg.exe
```

### 2. EJECUCIÓN
```bash
python ReproductorDefinitivo008.py
```

### 3. FLUJO DE TRABAJO

#### OPCIÓN A: DESCARGAR DE YOUTUBE
1. Pegar URL de YouTube en el campo correspondiente
2. Presionar "📥 DESCARGAR Y ORGANIZAR"
3. Esperar descarga y conversión automática
4. El archivo se carga automáticamente

#### OPCIÓN B: ARCHIVO LOCAL WAV
1. Presionar "📁 SELECCIONAR WAV LOCAL"
2. Elegir archivo WAV existente
3. El archivo se carga automáticamente

#### OPCIÓN C: ARCHIVO DE YOUTUBE DESCARGADO
1. Presionar "📺 CARGAR DE YOUTUBE"
2. Elegir de la carpeta AudiosYouTube/
3. El archivo se carga automáticamente

### 4. CONFIGURACIÓN
1. **Intervalo**: Cada cuántos segundos segmentar (por defecto: 5s)
2. **Repeticiones**: Cuántas veces repetir cada segmento (por defecto: 2)
3. **Velocidad Normal**: Velocidad primera reproducción (por defecto: 1.0x)
4. **Velocidad Repeticiones**: Velocidad para repeticiones (por defecto: 0.75x)
5. Presionar "✅ APLICAR" para confirmar cambios

### 5. REPRODUCCIÓN
1. Presionar "▶️ REPRODUCIR" para iniciar
2. Monitor de información en tiempo real:
   - Segmento actual/total
   - Repetición actual/total
   - Tiempo del segmento actual
   - Tiempo total transcurrido
   - Velocidad actual

---

## 📊 INFORMACIÓN TÉCNICA DETALLADA

### Algoritmo de Segmentación
```python
# Cálculo de bytes por segmento
frames_por_segundo = sample_rate * channels * sample_width
bytes_por_segundo = frames_por_segundo
bytes_por_segmento = int(bytes_por_segundo * intervalo_segundos)

# División física del archivo
for segmento in range(total_segmentos):
    inicio_byte = segmento * bytes_por_segmento
    fin_byte = min((segmento + 1) * bytes_por_segmento, total_bytes)
    datos_segmento = datos_audio[inicio_byte:fin_byte]
```

### Control de Velocidades
- **Velocidad Normal**: Modifica framerate del WAV = `sample_rate * velocidad_normal`
- **Velocidad Repeticiones**: Modifica framerate del WAV = `sample_rate * velocidad_repeticion`
- Archivos separados para cada velocidad por segmento

### Organización de Archivos
- **Nomenclatura YouTube**: `YYYYMMDD_HHMMSS_titulo_videoid.wav`
- **Segmentos Normales**: `seg_normal_[numero].wav`
- **Segmentos Lentos**: `seg_lento_[numero].wav`

---

## 🔍 MONITOREO Y DEBUGGING

### Información en Tiempo Real
- **Segmento**: X/Y donde X es actual e Y es total
- **Repetición**: X/Y donde X es actual e Y es configurado
- **Tiempo Segmento**: MM:SS / MM:SS (actual/total del segmento)
- **Tiempo Total**: MM:SS / MM:SS (transcurrido/duración total)
- **Velocidad**: Factor actual de reproducción

### Logs en Consola
```bash
🎵 Iniciando Reproductor Definitivo 008...
📺 Con descarga de YouTube organizada
🗂️ Archivos organizados por carpetas
🚀 Con control de velocidad avanzado
📁 Solo archivos WAV
🔧 Segmentación WAV nativa con Python
🎯 Velocidades independientes para normal y repeticiones
```

---

## ⚠️ SOLUCIÓN DE PROBLEMAS

### Problemas con PYTHON

#### Error: "'python' no se reconoce como comando"
**Solución**:
1. Reinstalar Python desde https://python.org/downloads/
2. Durante la instalación, marcar "Add Python to PATH"
3. Reiniciar CMD
4. Verificar con: `python --version`

#### Error: "Permission denied" al instalar paquetes
**Solución**:
```bash
# Usar como administrador o agregar --user
pip install --user pygame yt-dlp
```

### Problemas con PYGAME

#### Error: "No module named 'pygame'"
**Solución**:
```bash
pip install pygame
# Si falla, intentar:
pip install --upgrade pip
pip install pygame
```

#### Error: "pygame mixer not initialized"
**Solución**: El reproductor inicializa pygame automáticamente, pero si persiste:
```bash
# Reinstalar pygame
pip uninstall pygame
pip install pygame
```

### Problemas con YT-DLP

#### Error: "yt-dlp no está instalado"
**Solución**:
```bash
pip install yt-dlp
# Verificar:
yt-dlp --version
```

#### Error: "Unable to download video"
**Posibles causas**:
- URL inválida de YouTube
- Video privado o bloqueado
- Problemas de red

**Solución**:
1. Verificar que la URL sea válida
2. Probar con otro video público
3. Verificar conexión a internet

### Problemas con FFMPEG

#### Error: "ffmpeg no encontrado"
**Diagnóstico**:
```bash
# Verificar si existe el archivo
dir C:\ffmpeg\bin\ffmpeg.exe
```

**Solución paso a paso**:
1. Descargar desde: https://github.com/BtbN/FFmpeg-Builds/releases
2. Extraer archivo ZIP
3. Mover carpeta a `C:\ffmpeg\`
4. La ruta final debe ser: `C:\ffmpeg\bin\ffmpeg.exe`

#### Error: "ffmpeg failed to convert"
**Solución**:
1. Verificar espacio en disco
2. Verificar permisos de escritura
3. Intentar con otro video de YouTube

### Problemas Generales del Reproductor

#### Error: "Archivo no es WAV válido"
**Solución**:
- Solo se soportan archivos WAV
- Convertir otros formatos:
```bash
C:\ffmpeg\bin\ffmpeg.exe -i archivo.mp3 archivo.wav
```

#### Audio no progresa entre segmentos
**Diagnóstico**:
1. Verificar carpeta SegmentosTemp/ existe y tiene archivos
2. Comprobar espacio en disco
3. Verificar permisos de escritura

**Solución**:
- Usar botón "🧹 LIMPIAR TEMPORALES"
- Reiniciar la aplicación
- Verificar espacio en disco disponible

#### Interfaz no responde
**Solución**:
1. Cerrar y reiniciar la aplicación
2. Verificar que no hay otros reproductores ejecutándose
3. Comprobar uso de memoria del sistema

### Problemas de Codificación

#### Error: "UnicodeEncodeError"
**Solución**:
- El reproductor maneja automáticamente la codificación UTF-8
- Si persiste, ejecutar desde un CMD con codificación UTF-8:
```bash
chcp 65001
python ReproductorDefinitivo008.py
```

### Verificación Completa del Sistema

#### Script de Diagnóstico
```bash
# Ejecutar diagnóstico completo
python -c "
import sys
print(f'Python: {sys.version}')
try:
    import pygame
    print('pygame: OK')
except:
    print('pygame: ERROR')
try:
    import subprocess
    result = subprocess.run(['yt-dlp', '--version'], capture_output=True)
    print('yt-dlp: OK')
except:
    print('yt-dlp: ERROR')
import os
if os.path.exists('C:/ffmpeg/bin/ffmpeg.exe'):
    print('ffmpeg: OK')
else:
    print('ffmpeg: ERROR')
"
```

---

## 🚀 RENDIMIENTO Y LIMITACIONES

### Rendimiento
- **Tiempo de segmentación**: ~1-2 segundos por minuto de audio
- **Memoria**: Carga todo el archivo WAV en memoria
- **Archivos temporales**: 2 archivos por segmento (normal + lento)

### Limitaciones
- **Solo formato WAV**: No soporta MP3, MP4, etc. directamente
- **Windows específico**: Rutas y funcionalidades optimizadas para Windows
- **ffmpeg fijo**: Ruta hardcodeada en `C:\ffmpeg\bin\ffmpeg.exe`

---

## 📋 HISTORIAL DE VERSIONES

### Versión 008 (Actual)
- ✅ Información de tiempo completa restaurada
- ✅ Organización automática de archivos
- ✅ YouTube integrado con ffmpeg
- ✅ Control de velocidades independientes
- ✅ Interfaz mejorada con scroll

### Mejoras desde versión 007
- Restauración de displays de tiempo faltantes
- Tiempo de segmento actual/total
- Tiempo total transcurrido/duración
- Contador de repeticiones en tiempo real
- Velocidad actual visible

---

## 🎯 USO RECOMENDADO PARA APRENDIZAJE

### Configuraciones Sugeridas por Idioma

#### **Principiante**
- Intervalo: 3-5 segundos
- Repeticiones: 3-4 veces
- Velocidad normal: 0.8x
- Velocidad repetición: 0.6x

#### **Intermedio**
- Intervalo: 5-8 segundos
- Repeticiones: 2-3 veces
- Velocidad normal: 1.0x
- Velocidad repetición: 0.75x

#### **Avanzado**
- Intervalo: 8-15 segundos
- Repeticiones: 1-2 veces
- Velocidad normal: 1.2x
- Velocidad repetición: 0.9x

---

## 📞 SOPORTE

Para problemas técnicos:
1. Verificar requisitos del sistema
2. Comprobar dependencias instaladas
3. Revisar logs en consola
4. Limpiar archivos temporales con botón "🧹 LIMPIAR TEMPORALES"

---

**Desarrollado para aprendizaje de idiomas eficiente con repetición automática inteligente**