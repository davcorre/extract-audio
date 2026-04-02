#!/usr/bin/env python3
"""
Instalador Final - Extractor de Audio
Copia el ejecutable compilado a AppData y crea accesos directos
"""

import os
import sys
import shutil
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import threading

APP_NAME = "Extractor de Audio"
APP_VERSION = "1.0"
INSTALL_DIR = os.path.join(os.environ["LOCALAPPDATA"], APP_NAME)

# Buscar el ejecutable compilado
EXE_SOURCE = os.path.join(os.path.dirname(__file__), "dist", "Extractor de Audio.exe")

class InstallerUI:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} - Instalador")
        self.root.geometry("650x700")
        self.root.resizable(False, False)

        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, padx=20, pady=20)

        ttk.Label(header_frame, text=APP_NAME, font=("Arial", 24, "bold")).pack()
        ttk.Label(header_frame, text=f"Version {APP_VERSION}", font=("Arial", 10)).pack()
        ttk.Label(header_frame, text="Extrae audio de videos facilmente", font=("Arial", 10), foreground="gray").pack(pady=(5,0))

        ttk.Separator(main_frame).pack(fill=tk.X)

        content_frame = ttk.Frame(main_frame, padding="20")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ttk.Label(content_frame, text="Ubicacion de instalacion:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        ttk.Label(content_frame, text=INSTALL_DIR, font=("Arial", 9), foreground="blue").pack(anchor=tk.W, pady=(0,15))

        ttk.Label(content_frame, text="Progreso:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.progress = ttk.Progressbar(content_frame, mode="indeterminate", length=500)
        self.progress.pack(fill=tk.X, pady=(5,10))

        self.status = ttk.Label(content_frame, text="Listo para instalar", font=("Arial", 9), foreground="green")
        self.status.pack(anchor=tk.W, pady=(0,10))

        ttk.Label(content_frame, text="Detalles:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.log = tk.Text(content_frame, height=15, width=70, font=("Consolas", 8), bg="#f0f0f0")
        self.log.pack(fill=tk.BOTH, expand=True, pady=(5,15))

        scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, command=self.log.yview)
        scrollbar.place(in_=self.log, relx=1, rely=0, relheight=1)
        self.log.config(yscrollcommand=scrollbar.set)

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
            if not os.path.exists(EXE_SOURCE):
                raise FileNotFoundError(f"No se encuentra el ejecutable en {EXE_SOURCE}")

            self.status.config(text="Instalando...")
            self.log_msg("[1/4] Creando carpeta...")
            os.makedirs(INSTALL_DIR, exist_ok=True)
            self.log_msg("      OK")

            self.log_msg("")
            self.log_msg("[2/4] Copiando programa...")
            exe_dest = os.path.join(INSTALL_DIR, "Extractor de Audio.exe")
            shutil.copy2(EXE_SOURCE, exe_dest)
            self.log_msg("      OK - Programa instalado")

            self.log_msg("")
            self.log_msg("[3/4] Creando accesos directos...")
            self._create_shortcut()
            self.log_msg("      OK - Accesos creados")

            self.log_msg("")
            self.log_msg("[4/4] Finalizando...")
            self.progress.stop()
            self.status.config(text="Instalacion completada!", foreground="green")
            self.log_msg("      OK - Instalacion exitosa!")

            self.log_msg("")
            self.log_msg("=" * 50)
            self.log_msg("INSTALACION EXITOSA")
            self.log_msg("=" * 50)
            self.log_msg("")
            self.log_msg("El programa esta disponible en:")
            self.log_msg("  - Escritorio")
            self.log_msg("  - Menu Inicio")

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
            self.status.config(text="Error", foreground="red")
            self.log_msg(f"ERROR: {e}")
            messagebox.showerror("Error", f"Error durante la instalacion:\n{e}")
            self.btn_install.config(state=tk.NORMAL)

    def _create_shortcut(self):
        exe_dest = os.path.join(INSTALL_DIR, "Extractor de Audio.exe")

        # Escritorio
        desktop_path = os.path.join(os.environ["USERPROFILE"], "Desktop", "Extractor de Audio.lnk")
        self._create_lnk(desktop_path, exe_dest)

        # Menu Inicio
        start_menu_dir = os.path.join(
            os.environ["APPDATA"],
            "Microsoft", "Windows", "Start Menu", "Programs", APP_NAME
        )
        os.makedirs(start_menu_dir, exist_ok=True)
        start_menu_lnk = os.path.join(start_menu_dir, "Extractor de Audio.lnk")
        self._create_lnk(start_menu_lnk, exe_dest)

    def _create_lnk(self, shortcut_path, target_exe):
        vbs_code = f'''Set oWS = WScript.CreateObject("WScript.Shell")
Set oLink = oWS.CreateShortcut("{shortcut_path}")
oLink.TargetPath = "{target_exe}"
oLink.WorkingDirectory = "{os.path.dirname(target_exe)}"
oLink.Description = "{APP_NAME}"
oLink.Save
'''
        vbs_file = os.path.join(INSTALL_DIR, "_create_shortcut.vbs")
        try:
            with open(vbs_file, "w", encoding="utf-8") as f:
                f.write(vbs_code)
            subprocess.run(["cscript.exe", vbs_file], capture_output=True, timeout=5)
        except:
            pass
        finally:
            try:
                os.remove(vbs_file)
            except:
                pass

if __name__ == "__main__":
    if not os.path.exists(EXE_SOURCE):
        print(f"ERROR: No se encuentra {EXE_SOURCE}")
        print("Asegúrate de ejecutar desde la carpeta correcta")
        sys.exit(1)

    root = tk.Tk()
    app = InstallerUI(root)
    root.mainloop()
