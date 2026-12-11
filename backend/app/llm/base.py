from __future__ import annotations

from abc import ABC, abstractmethod

from app.models.schemas import EvaluacionIA, Vacante


class LLMProvider(ABC):
    """Interfaz para proveedores de IA (Ollama, Gemini, Groq, etc.)."""

    @abstractmethod
    async def evaluar_cv(self, texto_cv: str, vacante: Vacante) -> EvaluacionIA:
        """Evalúa un CV contra la vacante y devuelve un resultado estructurado."""
        raise NotImplementedError
