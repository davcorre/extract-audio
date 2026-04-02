import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import os
from pathlib import Path
import threading

class AudioExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Extractor de Audio de Videos")
        self.root.geometry("700x600")
        self.root.resizable(False, False)

        self.video_files = []
        self.output_folder = str(Path.home() / "Downloads")

        self.create_ui()

    def create_ui(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Título
        title = ttk.Label(main_frame, text="Extractor de Audio de Videos",
                         font=("Arial", 14, "bold"))
        title.grid(row=0, column=0, columnspan=2, pady=10)

        # Sección 1: Archivos
        ttk.Label(main_frame, text="1. Selecciona archivos de video:",
                 font=("Arial", 10, "bold")).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(10,5))

        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        self.btn_add = ttk.Button(btn_frame, text="Agregar Videos", command=self.add_videos)
        self.btn_add.pack(side=tk.LEFT, padx=5)

        self.btn_remove = ttk.Button(btn_frame, text="Remover Seleccionado", command=self.remove_video)
        self.btn_remove.pack(side=tk.LEFT, padx=5)

        # Lista de archivos
        self.file_listbox = tk.Listbox(main_frame, height=8)
        self.file_listbox.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)

        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.file_listbox.yview)
        scrollbar.grid(row=3, column=2, sticky=(tk.N, tk.S))
        self.file_listbox.config(yscrollcommand=scrollbar.set)

        # Sección 2: Carpeta de salida
        ttk.Label(main_frame, text="2. Carpeta de salida:",
                 font=("Arial", 10, "bold")).grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=(10,5))

        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        self.output_path = ttk.Entry(output_frame, width=50)
        self.output_path.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.output_path.insert(0, self.output_folder)

        self.btn_browse = ttk.Button(output_frame, text="Examinar", command=self.browse_folder)
        self.btn_browse.pack(side=tk.LEFT, padx=5)

        # Sección 3: Formato
        ttk.Label(main_frame, text="3. Formato de audio:",
                 font=("Arial", 10, "bold")).grid(row=6, column=0, columnspan=2, sticky=tk.W, pady=(10,5))

        format_frame = ttk.Frame(main_frame)
        format_frame.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        self.format_var = tk.StringVar(value="mp3")
        formats = ["mp3", "wav", "aac", "flac", "ogg"]
        for fmt in formats:
            ttk.Radiobutton(format_frame, text=fmt.upper(), variable=self.format_var,
                           value=fmt).pack(side=tk.LEFT, padx=10)

        # Progreso
        ttk.Label(main_frame, text="Progreso:",
                 font=("Arial", 10, "bold")).grid(row=8, column=0, columnspan=2, sticky=tk.W, pady=(10,5))

        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=9, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        # Log
        self.log_text = tk.Text(main_frame, height=8, width=80)
        self.log_text.grid(row=10, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)

        scrollbar_log = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar_log.grid(row=10, column=2, sticky=(tk.N, tk.S))
        self.log_text.config(yscrollcommand=scrollbar_log.set)

        # Botón de extracción
        self.btn_extract = ttk.Button(main_frame, text="Extraer Audio",
                                      command=self.extract_audio)
        self.btn_extract.grid(row=11, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)

        # Configurar columnas
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        main_frame.rowconfigure(10, weight=1)

    def add_videos(self):
        files = filedialog.askopenfilenames(
            title="Selecciona archivos de video",
            filetypes=[
                ("Video Files", "*.mp4 *.avi *.mov *.mkv *.flv *.wmv *.webm"),
                ("All Files", "*.*")
            ]
        )

        if files:
            self.video_files.extend(files)
            self.update_file_list()

    def remove_video(self):
        selection = self.file_listbox.curselection()
        if selection:
            index = selection[0]
            self.video_files.pop(index)
            self.update_file_list()

    def update_file_list(self):
        self.file_listbox.delete(0, tk.END)
        for file in self.video_files:
            self.file_listbox.insert(tk.END, Path(file).name)

    def browse_folder(self):
        folder = filedialog.askdirectory(title="Selecciona carpeta de salida")
        if folder:
            self.output_folder = folder
            self.output_path.delete(0, tk.END)
            self.output_path.insert(0, folder)

    def log_message(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()

    def extract_audio(self):
        if not self.video_files:
            messagebox.showwarning("Advertencia", "Por favor selecciona al menos un video")
            return

        output_folder = self.output_path.get()

        if not os.path.exists(output_folder):
            messagebox.showerror("Error", "La carpeta de salida no existe")
            return

        # Verificar FFmpeg
        try:
            subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True, timeout=5)
        except:
            messagebox.showerror("Error", "FFmpeg no se encuentra.\n\nAsegúrate de haber ejecutado instalar_ffmpeg_manual.ps1")
            return

        # Iniciar extracción en hilo separado
        thread = threading.Thread(target=self.run_extraction, args=(output_folder,))
        thread.daemon = True
        thread.start()

    def run_extraction(self, output_folder):
        self.btn_extract.config(state=tk.DISABLED)
        self.btn_add.config(state=tk.DISABLED)
        self.btn_remove.config(state=tk.DISABLED)
        self.btn_browse.config(state=tk.DISABLED)
        self.progress.start()
        self.log_text.delete(1.0, tk.END)

        # BUSQUEDA PRIORITARIA DE FFMPEG
        ffmpeg_exe = None

        # Prioridad 1: Carpeta de instalación local (AppData)
        local_ffmpeg = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'ffmpeg-bin', 'ffmpeg.exe')
        if os.path.exists(local_ffmpeg):
            ffmpeg_exe = local_ffmpeg

        # Prioridad 2: PATH del sistema
        if not ffmpeg_exe:
            try:
                result = subprocess.run(['ffmpeg', '-version'], capture_output=True, timeout=5)
                if result.returncode == 0:
                    ffmpeg_exe = 'ffmpeg'
            except:
                pass

        # Prioridad 3: Ubicaciones conocidas
        if not ffmpeg_exe:
            for path in ['ffmpeg.exe', 'C:\\ffmpeg\\bin\\ffmpeg.exe', 'C:\\Program Files\\ffmpeg\\bin\\ffmpeg.exe']:
                if os.path.exists(path):
                    try:
                        result = subprocess.run([path, '-version'], capture_output=True, timeout=5)
                        if result.returncode == 0:
                            ffmpeg_exe = path
                            break
                    except:
                        pass

        if not ffmpeg_exe:
            self.progress.stop()
            self.log_message("ERROR: FFmpeg no se encuentra")
            self.log_message("")
            self.log_message("Soluciones:")
            self.log_message("1. Ejecuta instalar_ffmpeg_manual.ps1")
            self.log_message("2. O descarga desde: https://ffmpeg.org/download.html")
            messagebox.showerror("Error", "FFmpeg no se encuentra.\n\nEjecutar: instalar_ffmpeg_manual.ps1")
            self.btn_extract.config(state=tk.NORMAL)
            self.btn_add.config(state=tk.NORMAL)
            self.btn_remove.config(state=tk.NORMAL)
            self.btn_browse.config(state=tk.NORMAL)
            return

        self.log_message(f"FFmpeg: {ffmpeg_exe}")
        self.log_message("")

        audio_format = self.format_var.get()
        success_count = 0
        error_count = 0

        for video_file in self.video_files:
            try:
                file_name = Path(video_file).name
                self.log_message(f"Procesando: {file_name}")

                base_name = Path(video_file).stem
                output_file = os.path.join(output_folder, f"{base_name}.{audio_format}")

                cmd = [
                    ffmpeg_exe,
                    '-i', video_file,
                    '-q:a', '0',
                    '-map', 'a',
                    '-y',
                    output_file
                ]

                result = subprocess.run(cmd, capture_output=True, text=True, timeout=None)

                if result.returncode == 0:
                    self.log_message(f"✓ Completado: {base_name}.{audio_format}")
                    success_count += 1
                else:
                    error_msg = result.stderr if result.stderr else "Error desconocido"
                    self.log_message(f"✗ Error en {file_name}: {error_msg}")
                    error_count += 1

            except Exception as e:
                self.log_message(f"✗ Error: {str(e)}")
                error_count += 1

        self.progress.stop()

        # Mostrar resultado
        self.log_message("")
        self.log_message(f"=== RESULTADO ===")
        self.log_message(f"Completados: {success_count}")
        self.log_message(f"Errores: {error_count}")

        if error_count == 0 and success_count > 0:
            self.log_message("")
            self.log_message("¡Extracción completada exitosamente!")
            messagebox.showinfo("Éxito", f"Se extrajeron {success_count} archivo(s) de audio exitosamente")
        elif error_count > 0:
            messagebox.showerror("Error", f"Se completaron {success_count} pero hubo {error_count} error(es)")

        self.btn_extract.config(state=tk.NORMAL)
        self.btn_add.config(state=tk.NORMAL)
        self.btn_remove.config(state=tk.NORMAL)
        self.btn_browse.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = AudioExtractorApp(root)
    root.mainloop()
