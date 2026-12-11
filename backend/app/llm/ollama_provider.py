from __future__ import annotations

import json

import httpx

from app.llm.base import LLMProvider
from app.models.schemas import EvaluacionIA, Vacante

PROMPT_EVALUACION = """Sos un asistente de RRHH. Evaluás CVs contra una vacante.
Respondé ÚNICAMENTE con JSON válido (sin markdown, sin texto extra).

Vacante: {nombre_vacante}
Descripción del perfil buscado:
{descripcion}

Keywords obligatorias: {keywords}

Texto del CV:
---
{texto_cv}
---

Devolvé un JSON con esta estructura exacta:
{{
  "clasificacion": "cumple" | "cumple_parcial" | "no_cumple",
  "resumen": "Resumen del perfil en 2-4 líneas, basado en evidencia del CV",
  "motivos": ["motivo 1", "motivo 2"],
  "alertas": ["alerta si falta evidencia o hay dudas"],
  "datos": {{
    "nombre": "nombre si aparece o null",
    "email": "email si aparece o null",
    "telefono": "teléfono si aparece o null",
    "ubicacion": "ubicación si aparece o null",
    "idiomas": ["idiomas detectados"]
  }}
}}

Reglas:
- Basate solo en evidencia del CV. No inventes información.
- Si un dato no está en el CV, usá null o lista vacía.
- "cumple" = encaja bien con el contexto y las keywords.
- "cumple_parcial" = cumple keywords pero el ajuste al contexto es parcial o dudoso.
- "no_cumple" = no encaja con el perfil buscado.
- Escribí el resumen y motivos en español.
"""


class OllamaProvider(LLMProvider):
    def __init__(self, model: str = "qwen2.5:7b-instruct", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url.rstrip("/")

    async def evaluar_cv(self, texto_cv: str, vacante: Vacante) -> EvaluacionIA:
        prompt = PROMPT_EVALUACION.format(
            nombre_vacante=vacante.nombre,
            descripcion=vacante.descripcion,
            keywords=", ".join(vacante.keywords_obligatorias) or "(sin keywords)",
            texto_cv=texto_cv[:12000],  # límite defensivo de contexto
        )

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                    "options": {"temperature": 0.1},
                },
            )
            response.raise_for_status()
            data = response.json()

        contenido = data.get("response", "{}")
        parsed = json.loads(contenido)
        return EvaluacionIA.model_validate(parsed)
