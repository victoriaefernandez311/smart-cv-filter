from __future__ import annotations

from pathlib import Path

import pdfplumber


def extraer_texto_pdf(ruta: str | Path) -> str:
    """Extrae texto de un PDF. Devuelve string vacío si no se pudo leer."""
    ruta = Path(ruta)
    texto_partes: list[str] = []

    # Intento 1: pdfplumber (suele funcionar bien con CVs de columnas)
    try:
        with pdfplumber.open(ruta) as pdf:
            for pagina in pdf.pages:
                texto = pagina.extract_text() or ""
                if texto.strip():
                    texto_partes.append(texto)
    except Exception:
        texto_partes = []

    if texto_partes:
        return "\n".join(texto_partes).strip()

    # Intento 2: PyMuPDF (fallback)
    try:
        import fitz  # pymupdf

        doc = fitz.open(ruta)
        for pagina in doc:
            texto = pagina.get_text("text") or ""
            if texto.strip():
                texto_partes.append(texto)
        doc.close()
    except Exception:
        return ""

    return "\n".join(texto_partes).strip()
