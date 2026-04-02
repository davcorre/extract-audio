#!/usr/bin/env python3
"""
Crea un instalador simple para Extractor de Audio.
El instalador copia el ejecutable existente a la carpeta de instalacion.
"""

import os
import shutil
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import threading
import sys

APP_NAME = "Extractor de Audio"
APP_VERSION = "1.0"
INSTALL_DIR = os.path.join(os.environ["LOCALAPPDATA"], APP_NAME)

# Buscar el script Python en múltiples ubicaciones (prioritario: carpeta actual)
SCRIPT_LOCATIONS = [
    os.path.join(os.getcwd(), "extract_audio_simple.py"),
    "extract_audio_simple.py",
    os.path.join(os.path.dirname(__file__), "extract_audio_simple.py"),
]

SCRIPT_SOURCE = None
for loc in SCRIPT_LOCATIONS:
    if os.path.exists(loc):
        SCRIPT_SOURCE = loc
        break

class InstallerUI:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} - Instalador")
        self.root.geometry("650x700")
        self.root.resizable(False, False)

        # Marco principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Encabezado
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, padx=20, pady=20)

        ttk.Label(header_frame, text=APP_NAME, font=("Arial", 24, "bold")).pack()
        ttk.Label(header_frame, text=f"Version {APP_VERSION}", font=("Arial", 10)).pack()
        ttk.Label(header_frame, text="Extrae audio de videos facilmente", font=("Arial", 10), foreground="gray").pack(pady=(5,0))

        ttk.Separator(main_frame).pack(fill=tk.X)

        # Contenido
        content_frame = ttk.Frame(main_frame, padding="20")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ttk.Label(content_frame, text="Ubicacion de instalacion:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        ttk.Label(content_frame, text=INSTALL_DIR, font=("Arial", 9), foreground="blue").pack(anchor=tk.W, pady=(0,15))

        ttk.Label(content_frame, text="Progreso:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.progress = ttk.Progressbar(content_frame, mode="indeterminate", length=500)
        self.progress.pack(fill=tk.X, pady=(5,10))

        self.status = ttk.Label(content_frame, text="Listo para instalar", font=("Arial", 9), foreground="green")
        self.status.pack(anchor=tk.W, pady=(0,10))

        ttk.Label(content_frame, text="Detalles de la instalacion:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.log = tk.Text(content_frame, height=15, width=70, font=("Consolas", 8), bg="#f0f0f0")
        self.log.pack(fill=tk.BOTH, expand=True, pady=(5,15))

        # Scrollbar para el log
        scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, command=self.log.yview)
        scrollbar.place(in_=self.log, relx=1, rely=0, relheight=1)
        self.log.config(yscrollcommand=scrollbar.set)

        # Boton de instalacion
        self.btn_install = tk.Button(
            content_frame,
            text="INSTALAR AHORA",
            command=self.install_start,
            font=("Arial", 14, "bold"),
            bg="#4CAF50",
            fg="white",
            padx=40,
            pady=15,
            cursor="hand2",
            activebackground="#45a049",
            relief=tk.RAISED,
            bd=2
        )
        self.btn_install.pack(pady=(0,10), fill=tk.X)

    def log_msg(self, msg):
        self.log.insert(tk.END, msg + "\n")
        self.log.see(tk.END)
        self.root.update()

    def install_start(self):
        self.btn_install.config(state=tk.DISABLED)
        self.progress.start()
        thread = threading.Thread(target=self.install)
        thread.daemon = True
        thread.start()

    def install(self):
        try:
            if not SCRIPT_SOURCE:
                raise FileNotFoundError("No se encuentra el archivo del programa (extract_audio_simple.py)")

            self.status.config(text="Instalando...")
            self.log_msg("[1/6] Creando carpeta de instalacion...")
            self.log_msg(f"      Ubicacion: {INSTALL_DIR}")
            os.makedirs(INSTALL_DIR, exist_ok=True)
            self.log_msg("      OK - Carpeta creada")

            self.log_msg("")
            self.log_msg("[2/6] Instalando programa...")
            script_dest = os.path.join(INSTALL_DIR, "extract_audio.py")
            self.log_msg(f"      Fuente: {SCRIPT_SOURCE}")
            self.log_msg(f"      Destino: {script_dest}")
            shutil.copy2(SCRIPT_SOURCE, script_dest)
            self.log_msg("      OK - Programa instalado")

            # También copiar requirements.txt si existe
            req_locations = [
                os.path.join(os.path.dirname(SCRIPT_SOURCE), "requirements.txt"),
                "requirements.txt",
                os.path.join(os.getcwd(), "requirements.txt"),
            ]
            for req_loc in req_locations:
                if os.path.exists(req_loc):
                    shutil.copy2(req_loc, os.path.join(INSTALL_DIR, "requirements.txt"))
                    break

            # Crear un wrapper que establece FFmpeg antes de ejecutar
            self.log_msg("")
            self.log_msg("[3a/6] Creando configuracion de FFmpeg...")
            ffmpeg_wrapper = os.path.join(INSTALL_DIR, "run.bat")
            ffmpeg_path = os.path.join(os.environ["LOCALAPPDATA"], "ffmpeg-bin")

            wrapper_code = f'''@echo off
set PATH={ffmpeg_path};%PATH%
python "{script_dest}"
pause
'''
            with open(ffmpeg_wrapper, "w") as f:
                f.write(wrapper_code)
            self.log_msg("      OK - Wrapper creado")

            exe_dest = script_dest

            self.log_msg("")
            self.log_msg("[3/6] Creando acceso directo en Escritorio...")
            desktop = os.path.join(os.environ["USERPROFILE"], "Desktop", f"{APP_NAME}.lnk")
            self._create_shortcut(desktop, exe_dest)
            self.log_msg("      OK - Acceso directo creado")

            self.log_msg("")
            self.log_msg("[4/6] Creando acceso directo en Menu Inicio...")
            start_menu = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu", "Programs", APP_NAME)
            os.makedirs(start_menu, exist_ok=True)
            self._create_shortcut(os.path.join(start_menu, f"{APP_NAME}.lnk"), exe_dest)
            self.log_msg("      OK - Acceso directo creado")

            self.log_msg("")
            self.log_msg("[5/6] Registrando en Windows...")
            self._register_windows()
            self.log_msg("      OK - Registrado en Windows")

            self.log_msg("")
            self.log_msg("[6/6] Instalacion completada...")
            self.log_msg("      OK - Todo listo!")

            self.progress.stop()
            self.status.config(text="Instalacion completada!", foreground="green")
            self.log_msg("")
            self.log_msg("=" * 50)
            self.log_msg("INSTALACION EXITOSA")
            self.log_msg("=" * 50)
            self.log_msg("")
            self.log_msg("El programa esta disponible en:")
            self.log_msg("  - Escritorio")
            self.log_msg("  - Menu Inicio")
            self.log_msg("  - Configuracion > Aplicaciones")

            messagebox.showinfo(
                "Exito",
                f"{APP_NAME} fue instalado correctamente.\n\n"
                "Puedes encontrarlo en:\n"
                "- Escritorio\n"
                "- Menu Inicio\n"
                "- Configuracion > Aplicaciones"
            )

            self.root.destroy()

        except Exception as e:
            self.progress.stop()
            self.status.config(text="Error")
            self.log_msg(f"ERROR: {e}")
            messagebox.showerror("Error", f"Error durante la instalacion:\n{e}")
            self.btn_install.config(state=tk.NORMAL)

    def _create_shortcut(self, shortcut_path, target_path):
        # Usar el wrapper .bat que ya tiene FFmpeg configurado
        ffmpeg_wrapper = os.path.join(INSTALL_DIR, "run.bat")

        vbs_code = f'''Set oWS = WScript.CreateObject("WScript.Shell")
sLinkFile = "{shortcut_path}"
Set oLink = oWS.CreateShortcut(sLinkFile)
oLink.TargetPath = "{ffmpeg_wrapper}"
oLink.WorkingDirectory = "{os.path.dirname(target_path)}"
oLink.Description = "{APP_NAME}"
oLink.Save
'''
        vbs_file = os.path.join(INSTALL_DIR, "_temp_shortcut.vbs")
        try:
            with open(vbs_file, "w", encoding="utf-8") as f:
                f.write(vbs_code)

            subprocess.run(["wscript.exe", vbs_file], capture_output=True, timeout=5)
        except Exception as e:
            self.log_msg(f"      Advertencia: No se pudo crear acceso directo ({e})")
        finally:
            if os.path.exists(vbs_file):
                try:
                    os.remove(vbs_file)
                except:
                    pass

    def _register_windows(self):
        import winreg
        try:
            uninstall_bat = os.path.join(INSTALL_DIR, "Uninstall.bat")
            with open(uninstall_bat, "w") as f:
                f.write(f'@echo off\n')
                f.write(f'taskkill /F /IM "{APP_NAME}.exe" 2>nul\n')
                f.write(f'timeout /t 1 /nobreak\n')
                f.write(f'rmdir /s /q "{INSTALL_DIR}"\n')
                f.write(f'reg delete "HKCU\\{os.path.basename(INSTALL_DIR)}" /f 2>nul\n')

            reg_key = r"Software\ExtractorDeAudio"
            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_key)
            winreg.SetValueEx(key, "InstallPath", 0, winreg.REG_SZ, INSTALL_DIR)
            winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
            winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, APP_VERSION)
            winreg.CloseKey(key)

            # Asegurar que FFmpeg está en el PATH
            ffmpeg_dir = os.path.join(os.environ["LOCALAPPDATA"], "ffmpeg-bin")
            if os.path.exists(ffmpeg_dir):
                self.log_msg("")
                self.log_msg("[Extra] Configurando PATH para FFmpeg...")
                try:
                    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_ALL_ACCESS)
                    try:
                        current_path, _ = winreg.QueryValueEx(key, "PATH")
                    except:
                        current_path = ""

                    if ffmpeg_dir not in current_path:
                        new_path = current_path + ";" + ffmpeg_dir if current_path else ffmpeg_dir
                        winreg.SetValueEx(key, "PATH", 0, winreg.REG_EXPAND_SZ, new_path)
                        self.log_msg("      OK - PATH configurado")
                    winreg.CloseKey(key)
                except Exception as e:
                    self.log_msg(f"      Advertencia: {e}")

            self.log_msg("Registrado en Windows")
        except Exception as e:
            self.log_msg(f"Advertencia: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = InstallerUI(root)
    root.mainloop()
