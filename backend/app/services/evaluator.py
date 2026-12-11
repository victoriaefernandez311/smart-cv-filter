from __future__ import annotations

from pathlib import Path

from app.llm.base import LLMProvider
from app.models.schemas import ResultadoCandidato, Vacante
from app.services.keyword_filter import evaluar_keywords
from app.services.pdf_extractor import extraer_texto_pdf


async def evaluar_candidato(ruta_pdf: str | Path, vacante: Vacante, llm: LLMProvider) -> ResultadoCandidato:
    """Flujo por CV: extraer texto -> filtrar keywords -> evaluar con IA."""
    ruta_pdf = Path(ruta_pdf)
    nombre_archivo = ruta_pdf.name

    texto = extraer_texto_pdf(ruta_pdf)
    if not texto.strip():
        return ResultadoCandidato(
            archivo=nombre_archivo,
            clasificacion="error",
            estado_keywords="No evaluado (sin texto)",
            texto_extraido=False,
            error="PDF no legible o sin texto extraíble (posible escaneado).",
            alertas=["PDF no legible o sin texto extraíble (posible escaneado)."],
        )

    encontradas, faltantes = evaluar_keywords(texto, vacante.keywords_obligatorias)
    if faltantes:
        estado_keywords = f"Faltan: {', '.join(faltantes)}"
    else:
        estado_keywords = "OK"

    # Si faltan keywords obligatorias, se marca como no cumple (hard filter).
    if faltantes:
        # Aun así pedimos resumen breve a la IA? No: ahorramos costo/tiempo.
        # Dejamos un resultado claro basado en regla.
        return ResultadoCandidato(
            archivo=nombre_archivo,
            clasificacion="no_cumple",
            estado_keywords=estado_keywords,
            keywords_encontradas=encontradas,
            keywords_faltantes=faltantes,
            resumen="No cumple keywords obligatorias.",
            alertas=[f"Falta keyword obligatoria: {k}" for k in faltantes],
            texto_extraido=True,
        )

    # Cumple keywords -> evaluación semántica con IA
    try:
        evaluacion = await llm.evaluar_cv(texto, vacante)
    except Exception as e:
        return ResultadoCandidato(
            archivo=nombre_archivo,
            clasificacion="error",
            estado_keywords=estado_keywords,
            keywords_encontradas=encontradas,
            keywords_faltantes=faltantes,
            texto_extraido=True,
            error=f"Error al evaluar con IA: {e}",
            alertas=[f"Error al evaluar con IA: {e}"],
        )

    return ResultadoCandidato(
        archivo=nombre_archivo,
        nombre=evaluacion.datos.nombre,
        email=evaluacion.datos.email,
        telefono=evaluacion.datos.telefono,
        clasificacion=evaluacion.clasificacion,
        estado_keywords=estado_keywords,
        keywords_encontradas=encontradas,
        keywords_faltantes=faltantes,
        resumen=evaluacion.resumen,
        motivos=evaluacion.motivos,
        alertas=evaluacion.alertas,
        idiomas_detectados=evaluacion.datos.idiomas,
        texto_extraido=True,
    )
