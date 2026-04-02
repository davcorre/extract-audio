# Inicio Rápido - Extractor de Audio

## Primer uso (5 minutos)

### Paso 1: Instalar FFmpeg
Es lo único que necesitas instalar manualmente:

1. Ve a: https://ffmpeg.org/download.html
2. Descarga la versión para Windows
3. Extrae la carpeta descargada
4. **Importante**: Agrega la carpeta `ffmpeg-xxx\bin` al PATH de Windows

   **Para agregar al PATH:**
   - Presiona `Win + X` y abre "System" (Sistema)
   - Haz clic en "Advanced system settings" (Configuración avanzada)
   - Haz clic en "Environment Variables" (Variables de entorno)
   - En "System variables", selecciona "Path" y haz clic en "Edit"
   - Haz clic en "New" y pega la ruta de la carpeta `bin` de FFmpeg
   - Haz clic en OK varias veces
   - **Reinicia Windows** para que los cambios surtan efecto

### Paso 2: Ejecutar la instalación
En la carpeta del programa, **haz doble clic en `instalar.bat`**

Esto instalará automáticamente todo lo necesario de Python.

### Paso 3: Ejecutar el programa
**Haz doble clic en `ejecutar.bat`**

Se abrirá la ventana del programa.

## Uso del Programa

1. **Agrega videos**: Haz clic en "Agregar Videos"
2. **Elige dónde guardar**: Haz clic en "Examinar" y selecciona una carpeta
3. **Elige formato**: Selecciona MP3 (recomendado) u otro formato
4. **Inicia**: Haz clic en "Extraer Audio"

¡Listo! El audio se guardará en la carpeta que seleccionaste.

## Verificación

Para verificar que FFmpeg está correctamente instalado:

1. Abre PowerShell o CMD
2. Escribe: `ffmpeg -version`
3. Si ves información sobre FFmpeg, ¡está correctamente instalado!

## Problemas?

- **"FFmpeg no está instalado"**: Revisa que agregaste FFmpeg al PATH y reiniciaste Windows
- **"No se encuentra el módulo"**: Ejecuta nuevamente `instalar.bat`
- **Otro problema**: Lee el archivo `README.md` para más detalles
