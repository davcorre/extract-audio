"""
Crea el instalador final empaquetando el .exe del programa dentro del instalador.
Ejecutar este script para generar "Extractor_de_Audio_Setup.exe"
"""

import os
import base64

# Leer el ejecutable del programa
exe_path = os.path.join("dist", "Extractor de Audio.exe")

if not os.path.exists(exe_path):
    print("ERROR: No se encuentra el ejecutable. Ejecuta PyInstaller primero.")
    exit(1)

print("Leyendo ejecutable...")
with open(exe_path, "rb") as f:
    exe_bytes = f.read()

exe_b64 = base64.b64encode(exe_bytes).decode("utf-8")
print(f"Ejecutable leido: {len(exe_bytes) / 1024 / 1024:.1f} MB")

# Generar el script del instalador
installer_code = f'''
import os
import sys
import base64
import subprocess
import winreg
import ctypes
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

APP_NAME = "Extractor de Audio"
APP_VERSION = "1.0"
INSTALL_DIR = os.path.join(os.environ["LOCALAPPDATA"], APP_NAME)
REG_KEY = r"Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\ExtractorDeAudio"
EXE_B64 = """{exe_b64}"""

class InstallerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Extractor de Audio - Instalador")
        self.root.geometry("500x380")
        self.root.resizable(False, False)
        self.create_ui()

    def create_ui(self):
        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Extractor de Audio", font=("Arial", 18, "bold")).pack(pady=(0,5))
        ttk.Label(frame, text="Version 1.0", font=("Arial", 10)).pack()
        ttk.Label(frame, text="Extrae audio de videos facilmente", font=("Arial", 10)).pack(pady=(0,20))

        ttk.Separator(frame).pack(fill=tk.X, pady=10)

        ttk.Label(frame, text=f"Se instalara en:", font=("Arial", 9)).pack(anchor=tk.W)
        ttk.Label(frame, text=INSTALL_DIR, font=("Arial", 9), foreground="gray").pack(anchor=tk.W, pady=(0,15))

        self.progress = ttk.Progressbar(frame, mode="indeterminate", length=400)
        self.progress.pack(pady=5)

        self.status = ttk.Label(frame, text="Listo para instalar", font=("Arial", 9))
        self.status.pack(pady=5)

        self.log = tk.Text(frame, height=6, width=55, font=("Consolas", 8))
        self.log.pack(pady=5)

        self.btn_install = ttk.Button(frame, text="Instalar", command=self.start_install)
        self.btn_install.pack(pady=10, ipadx=20, ipady=5)

    def log_msg(self, msg):
        self.log.insert(tk.END, msg + "\\n")
        self.log.see(tk.END)
        self.root.update()

    def start_install(self):
        self.btn_install.config(state=tk.DISABLED)
        self.progress.start()
        thread = threading.Thread(target=self.install)
        thread.daemon = True
        thread.start()

    def install(self):
        try:
            # Crear carpeta de instalacion
            self.status.config(text="Instalando archivos...")
            self.log_msg("Creando carpeta de instalacion...")
            os.makedirs(INSTALL_DIR, exist_ok=True)

            # Escribir el ejecutable
            self.log_msg("Copiando programa...")
            exe_data = base64.b64decode(EXE_B64)
            exe_dest = os.path.join(INSTALL_DIR, "Extractor de Audio.exe")
            with open(exe_dest, "wb") as f:
                f.write(exe_data)

            self.log_msg("Programa instalado correctamente")

            # Crear script de desinstalacion
            self.log_msg("Configurando desinstalador...")
            uninstall_script = os.path.join(INSTALL_DIR, "uninstall.py")
            uninstall_code = f"""
import os, shutil, winreg, sys
install_dir = r"{INSTALL_DIR}"
try:
    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"{REG_KEY}", 0, winreg.KEY_ALL_ACCESS)
    winreg.DeleteKey(key, "")
    winreg.CloseKey(key)
except:
    pass
try:
    winreg.DeleteKey(winreg.HKEY_CURRENT_USER, r"{REG_KEY}")
except:
    pass
start_menu = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu", "Programs", "{APP_NAME}")
if os.path.exists(start_menu):
    shutil.rmtree(start_menu, ignore_errors=True)
desktop = os.path.join(os.environ["USERPROFILE"], "Desktop", "{APP_NAME}.lnk")
if os.path.exists(desktop):
    os.remove(desktop)
import threading, time
def delete_dir():
    time.sleep(2)
    shutil.rmtree(install_dir, ignore_errors=True)
threading.Thread(target=delete_dir).start()
print("Desinstalacion completada")
"""
            with open(uninstall_script, "w") as f:
                f.write(uninstall_code)

            # Crear .bat de desinstalacion (para Windows)
            uninstall_bat = os.path.join(INSTALL_DIR, "Uninstall.bat")
            with open(uninstall_bat, "w") as f:
                f.write(f'@echo off\\npython "{uninstall_script}"\\npause\\n')

            # Crear acceso directo en Escritorio
            self.log_msg("Creando accesos directos...")
            desktop_path = os.path.join(os.environ["USERPROFILE"], "Desktop")
            self._create_shortcut(
                os.path.join(desktop_path, f"{APP_NAME}.lnk"),
                exe_dest
            )

            # Crear acceso directo en Menu Inicio
            start_menu_dir = os.path.join(
                os.environ["APPDATA"],
                "Microsoft", "Windows", "Start Menu", "Programs", APP_NAME
            )
            os.makedirs(start_menu_dir, exist_ok=True)
            self._create_shortcut(
                os.path.join(start_menu_dir, f"{APP_NAME}.lnk"),
                exe_dest
            )

            # Registrar en Windows para desinstalacion
            self.log_msg("Registrando en Windows...")
            try:
                key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_KEY)
                winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
                winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, APP_VERSION)
                winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, "Audio Tools")
                winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, INSTALL_DIR)
                winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'cmd /c "{uninstall_bat}"')
                winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
                winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)
                winreg.CloseKey(key)
                self.log_msg("Registrado en Windows")
            except Exception as e:
                self.log_msg(f"Advertencia registro: {{e}}")

            # Instalar FFmpeg si no existe
            self.status.config(text="Verificando FFmpeg...")
            self.log_msg("Verificando FFmpeg...")
            ffmpeg_path = os.path.join(os.environ["LOCALAPPDATA"], "ffmpeg-bin", "ffmpeg.exe")
            if os.path.exists(ffmpeg_path):
                self.log_msg("FFmpeg ya instalado")
            else:
                self.log_msg("Descargando FFmpeg...")
                self._install_ffmpeg()

            self.progress.stop()
            self.status.config(text="Instalacion completada!")
            self.log_msg("")
            self.log_msg("Instalacion completada exitosamente!")

            messagebox.showinfo(
                "Instalacion completada",
                f"{APP_NAME} fue instalado correctamente.\\n\\n"
                "Puedes encontrarlo en:\\n"
                "- Escritorio\\n"
                "- Menu Inicio\\n"
                "- Configuracion > Aplicaciones"
            )

            self.root.destroy()

        except Exception as e:
            self.progress.stop()
            self.status.config(text="Error en la instalacion")
            self.log_msg(f"ERROR: {{e}}")
            messagebox.showerror("Error", f"Error durante la instalacion:\\n{{e}}")
            self.btn_install.config(state=tk.NORMAL)

    def _create_shortcut(self, path, target):
        try:
            import win32com.client
            shell = win32com.client.Dispatch("WScript.Shell")
            shortcut = shell.CreateShortCut(path)
            shortcut.Targetpath = target
            shortcut.WorkingDirectory = os.path.dirname(target)
            shortcut.save()
        except:
            # Fallback: usar VBScript
            vbs = f"""
Set oWS = WScript.CreateObject("WScript.Shell")
sLinkFile = "{path}"
Set oLink = oWS.CreateShortcut(sLinkFile)
oLink.TargetPath = "{target}"
oLink.WorkingDirectory = "{os.path.dirname(target)}"
oLink.Save
"""
            vbs_path = os.path.join(INSTALL_DIR, "_temp_shortcut.vbs")
            with open(vbs_path, "w") as f:
                f.write(vbs)
            subprocess.run(["wscript", vbs_path], capture_output=True)
            if os.path.exists(vbs_path):
                os.remove(vbs_path)

    def _install_ffmpeg(self):
        try:
            ffmpeg_dir = os.path.join(os.environ["LOCALAPPDATA"], "ffmpeg-bin")
            ffmpeg_zip = os.path.join(os.environ["TEMP"], "ffmpeg.zip")
            url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl-shared.zip"

            import urllib.request
            urllib.request.urlretrieve(url, ffmpeg_zip)

            import zipfile, shutil
            os.makedirs(ffmpeg_dir, exist_ok=True)
            with zipfile.ZipFile(ffmpeg_zip, "r") as z:
                members = z.namelist()
                for member in members:
                    if "/bin/" in member and member.endswith(".exe"):
                        z.extract(member, os.environ["TEMP"])
                        src = os.path.join(os.environ["TEMP"], member)
                        dst = os.path.join(ffmpeg_dir, os.path.basename(member))
                        shutil.copy2(src, dst)

            os.remove(ffmpeg_zip)

            # Agregar al PATH del usuario
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_ALL_ACCESS)
            try:
                current_path, _ = winreg.QueryValueEx(key, "PATH")
            except:
                current_path = ""
            if ffmpeg_dir not in current_path:
                new_path = current_path + ";" + ffmpeg_dir
                winreg.SetValueEx(key, "PATH", 0, winreg.REG_EXPAND_SZ, new_path)
            winreg.CloseKey(key)

            self.log_msg("FFmpeg instalado correctamente")
        except Exception as e:
            self.log_msg(f"Advertencia FFmpeg: {{e}}")

if __name__ == "__main__":
    root = tk.Tk()
    app = InstallerApp(root)
    root.mainloop()
'''

# Guardar el instalador
installer_path = "installer_app.py"
with open(installer_path, "w", encoding="utf-8") as f:
    f.write(installer_code)

print("Script del instalador creado. Compilando...")

# Compilar el instalador con PyInstaller
import subprocess
result = subprocess.run([
    "pyinstaller",
    "--onefile",
    "--windowed",
    "--name", "Extractor_de_Audio_Setup",
    installer_path
], capture_output=True, text=True)

if result.returncode == 0:
    print("")
    print("=" * 50)
    print("INSTALADOR CREADO EXITOSAMENTE!")
    print("Ubicacion: dist\\Extractor_de_Audio_Setup.exe")
    print("=" * 50)
else:
    print("ERROR al compilar instalador:")
    print(result.stderr[-2000:])

# Limpiar archivo temporal
if os.path.exists(installer_path):
    os.remove(installer_path)
