#!/usr/bin/env python3
"""
Extractor de Audio - Version Final Simplificada
Un unico ejecutable que funciona sin instalacion
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import os
from pathlib import Path
import threading
import urllib.request
import zipfile
import sys

class AudioExtractor:
    def __init__(self, root):
        self.root = root
        self.root.title("Extractor de Audio")
        self.root.geometry("700x600")
        self.root.resizable(False, False)

        self.videos = []
        self.output_folder = str(Path.home() / "Downloads")

        self.create_ui()
        self.check_ffmpeg()

    def create_ui(self):
        frame = ttk.Frame(self.root, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Extractor de Audio", font=("Arial", 16, "bold")).pack(pady=10)

        ttk.Label(frame, text="1. Videos:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Agregar Videos", command=self.add_videos).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Remover", command=self.remove_video).pack(side=tk.LEFT, padx=5)

        self.listbox = tk.Listbox(frame, height=6)
        self.listbox.pack(fill=tk.BOTH, expand=True, pady=5)

        ttk.Label(frame, text="2. Carpeta:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(10,0))
        folder_frame = ttk.Frame(frame)
        folder_frame.pack(fill=tk.X, pady=5)
        self.folder_entry = ttk.Entry(folder_frame)
        self.folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,5))
        self.folder_entry.insert(0, self.output_folder)
        ttk.Button(folder_frame, text="Examinar", command=self.select_folder).pack(side=tk.LEFT)

        ttk.Label(frame, text="3. Formato:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(10,0))
        self.format_var = tk.StringVar(value="mp3")
        fmt_frame = ttk.Frame(frame)
        fmt_frame.pack(anchor=tk.W, pady=5)
        for fmt in ["mp3", "wav", "aac"]:
            ttk.Radiobutton(fmt_frame, text=fmt.upper(), variable=self.format_var, value=fmt).pack(side=tk.LEFT, padx=5)

        self.btn_extract = ttk.Button(frame, text="EXTRAER AUDIO", command=self.extract)
        self.btn_extract.pack(fill=tk.X, pady=10, ipady=10)

        self.log = tk.Text(frame, height=8, font=("Consolas", 8), bg="#f0f0f0")
        self.log.pack(fill=tk.BOTH, expand=True, pady=5)

    def log_msg(self, msg):
        self.log.insert(tk.END, msg + "\n")
        self.log.see(tk.END)
        self.root.update()

    def check_ffmpeg(self):
        self.ffmpeg_path = self.find_ffmpeg()
        if not self.ffmpeg_path:
            self.log_msg("FFmpeg no encontrado. Descargando...")
            if self.download_ffmpeg():
                self.ffmpeg_path = self.find_ffmpeg()
                if self.ffmpeg_path:
                    self.log_msg("OK - FFmpeg descargado")
            else:
                self.log_msg("ERROR - No se pudo descargar FFmpeg")

    def find_ffmpeg(self):
        paths = [
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'ffmpeg-bin', 'ffmpeg.exe'),
            'ffmpeg.exe',
            'ffmpeg',
        ]
        for path in paths:
            try:
                if os.path.exists(path):
                    subprocess.run([path, '-version'], capture_output=True, timeout=5, check=True)
                    return path
            except:
                pass
        return None

    def download_ffmpeg(self):
        try:
            ffmpeg_dir = os.path.join(os.environ['LOCALAPPDATA'], 'ffmpeg-bin')
            os.makedirs(ffmpeg_dir, exist_ok=True)

            zip_file = os.path.join(os.environ['TEMP'], 'ffmpeg.zip')
            self.log_msg("Descargando FFmpeg (puede tardar 2-3 min)...")

            # Descargar con reintentos
            for intento in range(3):
                try:
                    urllib.request.urlretrieve(
                        'https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl-shared.zip',
                        zip_file,
                        reporthook=lambda a, b, c: self.log_msg(f"Descargando... {int(a*b/c*100)}%") if a % 10 == 0 else None
                    )
                    break
                except Exception as e:
                    if intento < 2:
                        self.log_msg(f"Reintentando... ({intento+1}/3)")
                    else:
                        raise e

            self.log_msg("Extrayendo archivos...")
            extracted_count = 0

            with zipfile.ZipFile(zip_file, 'r') as z:
                # Extraer todos los archivos de /bin/
                for name in z.namelist():
                    if '/bin/' in name and name.endswith(('.exe', '.dll')):
                        z.extract(name, os.environ['TEMP'])
                        src = os.path.join(os.environ['TEMP'], name)
                        dst = os.path.join(ffmpeg_dir, os.path.basename(name))
                        import shutil
                        shutil.copy2(src, dst)
                        extracted_count += 1

            if extracted_count == 0:
                self.log_msg("ERROR: No se encontraron archivos de FFmpeg")
                return False

            self.log_msg(f"OK - {extracted_count} archivos instalados")

            # Limpiar
            try:
                os.remove(zip_file)
            except:
                pass

            return True

        except Exception as e:
            self.log_msg(f"ERROR descargando FFmpeg: {e}")
            self.log_msg("")
            self.log_msg("Soluciones:")
            self.log_msg("1. Verifica tu conexion a internet")
            self.log_msg("2. Descarga manualmente desde:")
            self.log_msg("   https://ffmpeg.org/download.html")
            self.log_msg("3. Coloca ffmpeg.exe en:")
            self.log_msg(f"   {os.path.join(os.environ['LOCALAPPDATA'], 'ffmpeg-bin')}")
            return False

    def add_videos(self):
        files = filedialog.askopenfilenames(
            filetypes=[("Videos", "*.mp4 *.avi *.mov *.mkv *.flv"), ("Todos", "*")]
        )
        self.videos.extend(files)
        self.update_list()

    def remove_video(self):
        idx = self.listbox.curselection()
        if idx:
            del self.videos[idx[0]]
            self.update_list()

    def update_list(self):
        self.listbox.delete(0, tk.END)
        for v in self.videos:
            self.listbox.insert(tk.END, Path(v).name)

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_folder = folder
            self.folder_entry.delete(0, tk.END)
            self.folder_entry.insert(0, folder)

    def extract(self):
        if not self.videos:
            messagebox.showwarning("Error", "Selecciona videos")
            return

        if not self.ffmpeg_path:
            messagebox.showerror("Error", "FFmpeg no disponible")
            return

        self.btn_extract.config(state=tk.DISABLED)
        thread = threading.Thread(target=self.do_extract)
        thread.daemon = True
        thread.start()

    def do_extract(self):
        self.log.delete(1.0, tk.END)
        fmt = self.format_var.get()
        output_dir = self.folder_entry.get()

        if not os.path.exists(output_dir):
            self.log_msg("ERROR: Carpeta no existe")
            self.btn_extract.config(state=tk.NORMAL)
            return

        success = 0
        error = 0

        for video in self.videos:
            try:
                name = Path(video).stem
                self.log_msg(f"Procesando: {name}...")

                output = os.path.join(output_dir, f"{name}.{fmt}")

                cmd = [self.ffmpeg_path, '-i', video, '-q:a', '0', '-map', 'a', '-y', output]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=None)

                if result.returncode == 0:
                    self.log_msg(f"OK - {name}.{fmt}")
                    success += 1
                else:
                    self.log_msg(f"ERROR - {name}")
                    error += 1
            except Exception as e:
                self.log_msg(f"ERROR: {e}")
                error += 1

        self.log_msg("")
        self.log_msg(f"Completados: {success}, Errores: {error}")
        if error == 0:
            messagebox.showinfo("Exito", f"Se extrajeron {success} archivos")
        else:
            messagebox.showerror("Error", f"{success} OK, {error} errores")

        self.btn_extract.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = AudioExtractor(root)
    root.mainloop()
