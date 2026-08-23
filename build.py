"""
Script para crear el ejecutable con PyInstaller
Ejecutar: python build.py
El exe se crea en el Desktop de Windows
"""
import subprocess
import sys
import os
import shutil
from pathlib import Path


def get_desktop():
    """Obtiene la ruta del Desktop en Windows"""
    # Intentar con environmental variable
    desktop = os.path.join(os.environ.get('USERPROFILE', ''), 'Desktop')
    if os.path.exists(desktop):
        return Path(desktop)
    # Fallback
    return Path.home() / "Desktop"


def build():
    print("Construyendo ejecutable...")
    
    desktop = get_desktop()
    sep = ";" if os.name == 'nt' else ":"
    
    # Borrar exe viejo si existe (ignorar si esta en uso)
    old_exe = desktop / "RecolectorMexico.exe"
    if old_exe.exists():
        try:
            old_exe.unlink()
            print("Ejecutable anterior eliminado")
        except PermissionError:
            print("Ejecutable anterior esta en uso, se creara con nombre nuevo")
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--console",
        "--name", "RecolectorCarreteras",
        "--version-file", "version_info.txt",
        "--manifest", "manifest.xml",
        f"--add-data=config{sep}config",
        f"--add-data=colectores{sep}colectores",
        f"--add-data=verificadores{sep}verificadores",
        f"--add-data=generadores{sep}generadores",
        "--hidden-import", "aiohttp",
        "--distpath", str(desktop),
        "main.py"
    ]
    
    result = subprocess.run(cmd, capture_output=False)
    
    if result.returncode == 0:
        # Crear carpeta de reportes al lado del exe
        reportes_dir = desktop / "Reportes_Carreteras"
        reportes_dir.mkdir(exist_ok=True)

        print(f"\nEjecutable creado en: {desktop / 'RecolectorCarreteras.exe'}")
        print(f"Carpeta de reportes: {reportes_dir}")
        print("\nPuedes mover el exe a cualquier lugar.")
        print("Se creara una carpeta 'Reportes_Carreteras' junto al exe la primera vez.")
    else:
        print("\nError al crear el ejecutable")
        sys.exit(1)


if __name__ == "__main__":
    build()
