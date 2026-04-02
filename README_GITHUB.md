# Extractor de Audio 🎵

Una aplicación simple para extraer audio de videos en Windows. Descarga e instala FFmpeg automáticamente.

## Características ✨

- ✅ Interfaz gráfica amigable (Tkinter)
- ✅ Soporta múltiples formatos de video (MP4, AVI, MOV, MKV, FLV, WMV, WEBM)
- ✅ Exporta a MP3, WAV, AAC, FLAC u OGG
- ✅ Descarga automática de FFmpeg
- ✅ Funciona en cualquier máquina Windows
- ✅ No requiere instalación compleja

## Uso 🚀

### Opción 1: Ejecutable (Recomendado)

1. Descarga `Extractor de Audio.exe` desde la carpeta `RELEASE`
2. Ejecuta el archivo
3. ¡Listo! La interfaz se abrirá automáticamente

### Opción 2: Desde el código Python

```bash
# Instala las dependencias (solo Tkinter, que viene con Python)
python -m pip install --upgrade pip

# Ejecuta el programa
python extractor_final.py
```

## Requisitos 📋

- **Windows 7 o superior**
- **Python 3.7+** (si ejecutas desde código)
- **Conexión a Internet** (para descargar FFmpeg automáticamente, si es necesario)

## Cómo funciona 🔧

1. **Selecciona videos** - Elige uno o varios videos de tu computadora
2. **Elige carpeta de salida** - Donde se guardarán los archivos de audio
3. **Selecciona formato** - MP3, WAV, AAC, FLAC u OGG
4. **Extrae** - El programa descargará FFmpeg si es necesario y extraerá el audio

## Archivos principales 📁

- `extractor_final.py` - Código fuente principal con descarga automática de FFmpeg
- `extract_audio_simple.py` - Versión alternativa que requiere FFmpeg preinstalado
- `RELEASE/Extractor de Audio.exe` - Ejecutable compilado

## Desarrollo 👨‍💻

### Compilar a ejecutable

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "Extractor de Audio" extractor_final.py
```

El ejecutable se generará en la carpeta `dist/`.

## FFmpeg 🎥

Este programa utiliza **FFmpeg** para procesar videos. FFmpeg se descarga automáticamente al ejecutar el programa si no está instalado.

- **¿Es seguro?** Sí, FFmpeg es software libre y de código abierto ampliamente utilizado
- **¿Ocupa mucho espacio?** Aproximadamente 200 MB en `%LOCALAPPDATA%\ffmpeg-bin`

## Solución de problemas 🔧

### "FFmpeg no se encuentra"
- Asegúrate de tener conexión a Internet
- El programa intentará descargar FFmpeg automáticamente
- Si falla, reinicia el programa

### "El archivo de audio no se creó"
- Verifica que la carpeta de salida existe y tienes permisos de escritura
- Comprueba que el video no está dañado
- Intenta con otro formato de audio

### Error "avformat-62.dll no encontrado"
- Reinicia el programa para que complete la descarga de FFmpeg
- Elimina la carpeta `%LOCALAPPDATA%\ffmpeg-bin` y reinicia

## Desinstalar 🗑️

### Si usas el ejecutable
- Simplemente elimina el archivo `.exe`
- Opcionalmente, elimina `%LOCALAPPDATA%\ffmpeg-bin` para liberar espacio

### Si instalaste FFmpeg manualmente
```bash
rmdir /s %LOCALAPPDATA%\ffmpeg-bin
```

## Licencia 📜

Este proyecto usa FFmpeg bajo licencia GPL. Para más información:
- [FFmpeg License](https://ffmpeg.org/legal.html)

## Autor ✍️

Creado para simplificar la extracción de audio de videos en Windows.

---

**¿Problemas o sugerencias?** Abre un issue en GitHub.
