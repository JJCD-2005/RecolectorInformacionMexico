"""
Generador de informes Word (.docx) con las noticias recolectadas
"""
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.settings import Config

COLOR_LINK = "0563C1"
COLOR_GRIS = RGBColor(0x59, 0x59, 0x59)


def _agregar_hipervinculo(parrafo, url: str, texto: str) -> None:
    """Inserta un hipervinculo clicable dentro de un parrafo"""
    part = parrafo.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )

    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")

    color = OxmlElement("w:color")
    color.set(qn("w:val"), COLOR_LINK)
    rPr.append(color)

    subrayado = OxmlElement("w:u")
    subrayado.set(qn("w:val"), "single")
    rPr.append(subrayado)

    run.append(rPr)

    t = OxmlElement("w:t")
    t.text = texto
    run.append(t)

    hyperlink.append(run)
    parrafo._p.append(hyperlink)


def _parsear_fecha(fecha_iso: str) -> Optional[datetime]:
    """Parsea fecha ISO normalizada a UTC sin timezone (para ordenar sin errores)"""
    try:
        dt = datetime.fromisoformat(fecha_iso)
    except (TypeError, ValueError):
        return None
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def _formatear_fecha(fecha_iso: str) -> str:
    """Formatea fecha ISO a dd/mm/yyyy HH:MM"""
    dt = _parsear_fecha(fecha_iso)
    if dt is None:
        return fecha_iso or "Sin fecha"
    return dt.strftime("%d/%m/%Y %H:%M")


def _agregar_noticia(doc: Document, noticia: Dict) -> None:
    """Agrega una noticia al documento: titulo + link + fuente/fecha"""
    titulo_parrafo = doc.add_paragraph()
    titulo_run = titulo_parrafo.add_run(noticia.get("titulo", ""))
    titulo_run.bold = True
    titulo_run.font.size = Pt(12)

    enlace_parrafo = doc.add_paragraph()
    enlace_parrafo.paragraph_format.space_after = Pt(2)
    url = noticia.get("url") or ""
    if url:
        enlace_parrafo.add_run("Enlace: ")
        _agregar_hipervinculo(enlace_parrafo, url, url)
    else:
        enlace_parrafo.add_run("Sin enlace disponible")

    meta_parrafo = doc.add_paragraph()
    meta_run = meta_parrafo.add_run(
        f"{noticia.get('fuente', 'Desconocida').replace('_', ' ').title()}"
        f" | {_formatear_fecha(noticia.get('fecha', ''))}"
    )
    meta_run.font.size = Pt(9)
    meta_run.font.color.rgb = COLOR_GRIS
    meta_parrafo.paragraph_format.space_after = Pt(14)


def generar_informe(noticias: List[Dict], reportes_dir: Optional[Path] = None) -> Path:
    """Genera el informe Word dentro de una subcarpeta con fecha y hora de creacion"""
    if reportes_dir is None:
        reportes_dir = Config.REPORTES_DIR

    ahora = datetime.now()

    doc = Document()
    doc.add_heading("Informe de Noticias - Carreteras México", level=0)

    resumen = doc.add_paragraph()
    resumen_run = resumen.add_run(
        f"Generado: {ahora.strftime('%d/%m/%Y %H:%M')}"
        f" | Total de noticias: {len(noticias)}"
    )
    resumen_run.font.size = Pt(10)
    resumen_run.font.color.rgb = COLOR_GRIS

    grupos: Dict[str, List[Dict]] = {}
    for noticia in noticias:
        grupos.setdefault(noticia.get("fuente", "otros"), []).append(noticia)

    for fuente in sorted(grupos):
        items = sorted(
            grupos[fuente],
            key=lambda n: _parsear_fecha(n.get("fecha", "")) or datetime.min,
            reverse=True,
        )
        doc.add_heading(fuente.replace("_", " ").title(), level=1)
        for noticia in items:
            _agregar_noticia(doc, noticia)

    carpeta_ejecucion = reportes_dir / ahora.strftime("%Y-%m-%d_%H-%M-%S")
    carpeta_ejecucion.mkdir(parents=True, exist_ok=True)
    ruta = carpeta_ejecucion / f"Informe_{ahora.strftime('%Y%m%d_%H%M%S')}.docx"
    doc.save(ruta)
    return ruta
