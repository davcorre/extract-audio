# Extractor de Audio de Videos

Un programa simple y fácil para extraer audio de videos en Windows.

## ⚡ Instalación (1 clic)

**Solo necesitas hacer esto UNA VEZ:**

1. Abre la carpeta `extract-audio`
2. **Haz clic derecho** en `INSTALAR_Y_EJECUTAR.ps1`
3. Selecciona **"Ejecutar con PowerShell"**
4. Presiona **YES** si aparece un dialogo
5. **¡Listo!** El programa se abrirá automáticamente

> **Nota:** La primera vez tarda 1-2 minutos porque descarga FFmpeg (es un archivo grande)

---

## 🚀 Uso

Después de instalar, tienes dos formas de ejecutar:

### Forma 1 (Recomendada)
- Haz **doble clic** en el acceso directo **"Extractor de Audio"** en tu escritorio

### Forma 2
- Ve a la carpeta `extract-audio`
- Haz **doble clic** en `ejecutar.bat`

---

## 📝 Cómo extraer audio

1. **Agregar videos** → Selecciona uno o más videos
2. **Carpeta de salida** → Elige dónde guardar los audios
3. **Formato** → Selecciona MP3, WAV, etc.
4. **Extraer Audio** → Presiona el botón
5. **¡Listo!** Los audios se guardarán

---

## ⚙️ Requisitos

- **Python 3.8+** (descargalo desde https://www.python.org/downloads/)
  - **IMPORTANTE:** Al instalar, marca "Add Python to PATH"
- Windows 10 o posterior

---

## 📁 Archivos incluidos

- `extract_audio_simple.py` - Programa principal
- `INSTALAR_Y_EJECUTAR.ps1` - Instalador automático (usa esto)
- `ejecutar.bat` - Para ejecutar después de instalar
- `requirements.txt` - Dependencias de Python
- `README_COMPARTIR.md` - Esta guía

---

## ❓ Problemas

### "Python no está instalado"
→ Descárgalo desde https://www.python.org/downloads/

### "No puedo ejecutar con PowerShell"
→ Abre PowerShell manualmente y ejecuta:
```powershell
powershell -ExecutionPolicy Bypass -File INSTALAR_Y_EJECUTAR.ps1
```

### El programa no abre
→ Abre una terminal en la carpeta y ejecuta:
```bash
python extract_audio_simple.py
```

---

## 🎯 Características

✅ Interfaz simple y fácil de usar
✅ Extrae múltiples videos a la vez
✅ Soporta muchos formatos de video
✅ Múltiples formatos de salida (MP3, WAV, AAC, FLAC, OGG)
✅ Instalación automática de FFmpeg
✅ Log de progreso en tiempo real

---

**¡Disfruta extrayendo audio de tus videos!** 🎵
