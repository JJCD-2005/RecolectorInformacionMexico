"""
Recolector de Información México
Uso:
  python main.py              -> Recolectar + generar informe Word y abrirlo
  python main.py --collect    -> Solo recolectar y generar el informe
  python main.py --build      -> Crear ejecutable
"""
import asyncio
import os
import subprocess
import sys
from pathlib import Path

# Detectar si es ejecutable o script
if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).parent

from colectores.news_collector import NewsCollector
from config.settings import Config
from generadores.doc_generator import generar_informe
from verificadores.data_verifier import DataVerifier

REPORTES_DIR = Config.REPORTES_DIR


async def collect_news():
    """Recolecta noticias y genera el informe Word"""
    print("Recolectando noticias...")

    collector = NewsCollector()
    verifier = DataVerifier()

    news = await collector.collect_all()
    if not news:
        print("No se recolectaron noticias")
        return None

    verified = verifier.cross_reference(news)

    total = len(verified)
    v = sum(1 for n in verified if n.get("verificado", False))
    s = sum(1 for n in verified if n.get("riesgo_fake", {}).get("sospechoso", False))

    print(f"Recolectadas: {total} noticias")
    print(f"Verificadas: {v} | Sospechosas: {s}")

    informe = generar_informe(verified, REPORTES_DIR)
    print(f"Carpeta de reportes: {informe.parent}")
    print(f"Informe generado en: {informe}")

    return informe


def abrir_documento(ruta: Path):
    """Abre el documento con la aplicacion predeterminada"""
    try:
        if sys.platform == "win32":
            os.startfile(ruta)
        else:
            subprocess.run(["xdg-open", str(ruta)], check=False)
    except Exception as e:
        print(f"No se pudo abrir el documento: {e}")


def build_executable():
    """Crea el ejecutable"""
    print("Construyendo ejecutable...")
    result = subprocess.run([sys.executable, "build.py"])
    if result.returncode == 0:
        print("Ejecutable creado en: Escritorio/RecolectorCarreteras.exe")


def main():
    args = sys.argv[1:]

    if "--build" in args:
        build_executable()
        return

    informe = asyncio.run(collect_news())
    if informe is None:
        return

    if "--collect" not in args:
        print("\nAbriendo informe...")
        abrir_documento(informe)


if __name__ == "__main__":
    main()
