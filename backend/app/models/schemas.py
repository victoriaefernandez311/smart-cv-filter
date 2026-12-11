from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


# --- Esquema de evaluación (salida de la IA) ---

class DatosCandidato(BaseModel):
    nombre: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    ubicacion: Optional[str] = None
    idiomas: list[str] = Field(default_factory=list)


class EvaluacionIA(BaseModel):
    """Respuesta estructurada que debe devolver la IA para cada CV."""

    clasificacion: Literal["cumple", "cumple_parcial", "no_cumple"]
    resumen: str = Field(description="Resumen del perfil (2-4 líneas)")
    motivos: list[str] = Field(default_factory=list, description="Motivos de ajuste")
    alertas: list[str] = Field(default_factory=list, description="Alertas o dudas")
    datos: DatosCandidato = Field(default_factory=DatosCandidato)


# --- Dominio del proceso ---

class Vacante(BaseModel):
    nombre: str
    descripcion: str = Field(description="Contexto/perfil buscado en texto libre")
    keywords_obligatorias: list[str] = Field(default_factory=list)


class ResultadoCandidato(BaseModel):
    archivo: str
    nombre: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    clasificacion: Literal["cumple", "cumple_parcial", "no_cumple", "error"]
    estado_keywords: str
    keywords_encontradas: list[str] = Field(default_factory=list)
    keywords_faltantes: list[str] = Field(default_factory=list)
    resumen: str = ""
    motivos: list[str] = Field(default_factory=list)
    alertas: list[str] = Field(default_factory=list)
    idiomas_detectados: list[str] = Field(default_factory=list)
    texto_extraido: bool = True
    error: Optional[str] = None


class EstadoProceso(BaseModel):
    proceso_id: str
    estado: Literal["pendiente", "procesando", "completado", "cancelado", "error"]
    total: int = 0
    procesados: int = 0
    archivo_actual: Optional[str] = None
    mensaje: Optional[str] = None


class ProcesoCreate(BaseModel):
    vacante: Vacante


class Proceso(BaseModel):
    id: str
    vacante: Vacante
    estado: Literal["pendiente", "procesando", "completado", "cancelado", "error"] = "pendiente"
    total: int = 0
    procesados: int = 0
    creado_en: datetime
    resultados: list[ResultadoCandidato] = Field(default_factory=list)
