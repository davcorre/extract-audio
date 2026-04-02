# Extractor de Audio de Videos

Programa para Windows que extrae audio de videos y lo guarda en una carpeta de tu PC.

## Requisitos

- Python 3.8 o superior
- FFmpeg instalado en tu sistema

## Instalación

### 1. Instalar Python (si no lo tienes)
Descárgalo desde: https://www.python.org/downloads/

### 2. Instalar FFmpeg
Descárgalo desde: https://ffmpeg.org/download.html

Después de descargar, extrae el archivo y agrega la carpeta `bin` a tu PATH de Windows:
1. Abre "Variables de entorno" (Environment Variables)
2. Edita la variable PATH
3. Agrega la ruta a la carpeta `bin` de FFmpeg

### 3. Instalar dependencias de Python
Abre PowerShell o CMD en esta carpeta y ejecuta:

```bash
pip install -r requirements.txt
```

## Uso

Ejecuta el programa:

```bash
python extract_audio.py
```

### Pasos para extraer audio:

1. **Selecciona videos**: Haz clic en "Agregar Videos" para seleccionar uno o más archivos de video
2. **Elige carpeta de salida**: Selecciona dónde guardar los archivos de audio
3. **Elige formato**: Selecciona el formato de audio (mp3, wav, aac, flac, ogg)
4. **Haz clic en "Extraer Audio"**: El programa procesará todos los videos

## Formatos soportados

### Entrada (Video)
- MP4
- AVI
- MOV
- MKV
- FLV
- WMV
- Y muchos más...

### Salida (Audio)
- MP3 (recomendado)
- WAV
- AAC
- FLAC
- OGG

## Solución de problemas

### Error: "FFmpeg no está instalado"
- Descarga FFmpeg desde https://ffmpeg.org/download.html
- Asegúrate de agregarlo al PATH del sistema

### El programa no responde
- Algunos videos grandes pueden tardar varios minutos en procesar
- Puedes ver el progreso en el log de estado

## Notas

- Los archivos de audio se guardarán con el mismo nombre que el video original
- Los videos originales no se modifican
- La calidad del audio depende de la calidad del video original
