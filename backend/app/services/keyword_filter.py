from __future__ import annotations

import re
import unicodedata


def normalizar(texto: str) -> str:
    """Minúsculas y sin tildes para matching flexible (ES/EN/PT)."""
    texto = texto.lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return texto


def evaluar_keywords(texto_cv: str, keywords_obligatorias: list[str]) -> tuple[list[str], list[str]]:
    """Devuelve (encontradas, faltantes) usando coincidencia flexible."""
    texto_norm = normalizar(texto_cv)
    encontradas: list[str] = []
    faltantes: list[str] = []

    for kw in keywords_obligatorias:
        kw_norm = normalizar(kw).strip()
        if not kw_norm:
            continue
        # Coincidencia por palabra/frase dentro del texto normalizado
        patron = r"(?<!\w)" + re.escape(kw_norm) + r"(?!\w)"
        if re.search(patron, texto_norm):
            encontradas.append(kw)
        else:
            faltantes.append(kw)

    return encontradas, faltantes
