from __future__ import annotations

from datetime import datetime
from pathlib import Path

from openpyxl import Workbook

from app.models.schemas import Proceso


COLUMNAS = [
    "archivo",
    "nombre",
    "email",
    "telefono",
    "clasificacion",
    "estado_keywords",
    "keywords_encontradas",
    "keywords_faltantes",
    "resumen",
    "motivos",
    "alertas",
    "idiomas_detectados",
    "fecha_proceso",
    "vacante",
]


def exportar_proceso_excel(proceso: Proceso, carpeta_salida: str | Path) -> Path:
    """Genera un .xlsx con una fila por candidato."""
    carpeta = Path(carpeta_salida)
    carpeta.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    ws = wb.active
    ws.title = "Resultados"
    ws.append(COLUMNAS)

    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
    for r in proceso.resultados:
        ws.append(
            [
                r.archivo,
                r.nombre or "",
                r.email or "",
                r.telefono or "",
                r.clasificacion,
                r.estado_keywords,
                ", ".join(r.keywords_encontradas),
                ", ".join(r.keywords_faltantes),
                r.resumen,
                " | ".join(r.motivos),
                " | ".join(r.alertas),
                ", ".join(r.idiomas_detectados),
                fecha,
                proceso.vacante.nombre,
            ]
        )

    # Ajuste simple de ancho
    for col in ws.columns:
        letra = col[0].column_letter
        ws.column_dimensions[letra].width = min(40, max(12, len(str(col[0].value or "")) + 2))

    nombre_archivo = f"resultados_{_slug(proceso.vacante.nombre)}_{proceso.id[:8]}.xlsx"
    ruta = carpeta / nombre_archivo
    wb.save(ruta)
    return ruta


def _slug(texto: str) -> str:
    limpio = "".join(ch.lower() if ch.isalnum() else "-" for ch in texto).strip("-")
    while "--" in limpio:
        limpio = limpio.replace("--", "-")
    return limpio[:40] or "proceso"
