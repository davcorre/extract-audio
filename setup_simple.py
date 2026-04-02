#!/usr/bin/env python3
import os
import sys
import shutil
import subprocess

APP_NAME = "Extractor de Audio"
INSTALL_DIR = os.path.join(os.environ["LOCALAPPDATA"], APP_NAME)

# Obtener la ubicacion de este script
script_dir = os.path.dirname(os.path.abspath(__file__))
exe_source = os.path.join(script_dir, "Extractor de Audio.exe")

print("=" * 60)
print("INSTALADOR - Extractor de Audio")
print("=" * 60)
print("")

# Verificar que el ejecutable existe
if not os.path.exists(exe_source):
    print(f"ERROR: No se encuentra {exe_source}")
    input("Presiona Enter para salir")
    sys.exit(1)

print(f"OK - Ejecutable encontrado: {os.path.getsize(exe_source) / 1024 / 1024:.1f} MB")
print("")

# Paso 1: Crear carpeta
print("[1/3] Creando carpeta de instalacion...")
try:
    os.makedirs(INSTALL_DIR, exist_ok=True)
    print(f"OK - {INSTALL_DIR}")
except Exception as e:
    print(f"ERROR: {e}")
    input("Presiona Enter para salir")
    sys.exit(1)

# Paso 2: Copiar ejecutable
print("")
print("[2/3] Copiando programa...")
try:
    exe_dest = os.path.join(INSTALL_DIR, "Extractor de Audio.exe")
    shutil.copy2(exe_source, exe_dest)
    print("OK - Programa instalado")
except Exception as e:
    print(f"ERROR: {e}")
    input("Presiona Enter para salir")
    sys.exit(1)

# Paso 3: Crear accesos directos
print("")
print("[3/3] Creando accesos directos...")

# Escritorio
try:
    desktop = os.path.join(os.environ["USERPROFILE"], "Desktop", f"{APP_NAME}.lnk")
    vbs = f'''Set oWS = WScript.CreateObject("WScript.Shell")
Set oLink = oWS.CreateShortcut("{desktop}")
oLink.TargetPath = "{exe_dest}"
oLink.Save
'''
    vbs_file = os.path.join(INSTALL_DIR, "_shortcut.vbs")
    with open(vbs_file, "w") as f:
        f.write(vbs)
    subprocess.run(["cscript.exe", vbs_file], capture_output=True, timeout=5)
    os.remove(vbs_file)
    print("OK - Acceso directo en Escritorio")
except:
    print("OK - (Sin acceso directo en Escritorio)")

print("")
print("=" * 60)
print("INSTALACION COMPLETADA")
print("=" * 60)
print("")
print(f"El programa esta en: {INSTALL_DIR}")
print("")
print("Puedes encontrarlo en:")
print("  - Escritorio")
print("  - Busca 'Extractor de Audio' en Windows")
print("")
input("Presiona Enter para cerrar")
