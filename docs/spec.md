# Smart CV Filter - Especificación MVP

## 1. Objetivo
Web local e intuitiva para cargar CVs en PDF, definir una vacante (contexto + keywords obligatorias) y obtener un listado priorizado de candidatos que cumplen el perfil, con resumen y justificación por candidato. Resultados exportables a Excel.

## 2. Contexto de uso
- **Usuarios:** primero 1 persona; luego equipo pequeño.
- **Volumen:** ~150–200 CVs por proceso.
- **Idiomas de CV/vacante:** español, inglés y portugués (mixto).
- **Ejecución:** local (PC).
- **Privacidad:** CVs se procesan localmente; no se suben a servicios externos por defecto.
- **Costo IA:** gratis.

## 3. Alcance MVP

### Entrada
- Carga masiva de CVs en PDF (drag & drop, múltiples archivos).
- Formulario de vacante:
  - Nombre del proceso/vacante.
  - Descripción/contexto del perfil buscado (texto libre).
  - Keywords obligatorias (lista).

### Procesamiento
- Extracción de texto de cada PDF (soporte ES/EN/PT).
- **Filtro duro (obligatorio):** verifica si el CV contiene las keywords obligatorias.
  - Si falta alguna keyword obligatoria → marcado como `No cumple (falta X)`.
- **Evaluación con IA (local):** genera por candidato:
  - `clasificacion`: `Cumple` / `Cumple parcial` / `No cumple`
  - `resumen` del perfil (2–4 líneas)
  - `motivos` de ajuste (bullets)
  - `alertas` (requisitos dudosos/faltantes)
  - `datos` extraídos (nombre, email, teléfono, idiomas, experiencia relevante) cuando estén visibles
- PDFs sin texto legible: marcar como `PDF no legible (posible escaneado)`.

### Salida
- Tabla en pantalla con estado, clasificación, keywords cumplidas/faltantes, resumen, contacto, archivo.
- Filtros y orden: por estado, por keyword, búsqueda por nombre.
- Exportar a Excel (`.xlsx`) el resultado del proceso.
- Guardado local del proceso (reabrir/reexportar).

### Fuera del MVP (fase 2)
- Login/roles para equipo.
- OCR automático para PDFs escaneados (Tesseract).
- Chat sobre los CVs.
- Pesos/scoring numérico avanzado.
- Integración con correo/ATS.

## 4. Flujo de usuario (pantallas)
1. **Inicio / Procesos:** lista de procesos guardados + “Nuevo proceso”.
2. **Nuevo proceso:** subir PDFs + completar vacante (contexto + keywords obligatorias) + “Procesar”.
3. **Procesando:** barra de progreso (ej. 37/180 CVs), opción de cancelar.
4. **Resultados (tabla):**
   - Candidatos que cumplen primero.
   - Panel lateral/modal con resumen completo, motivos y evidencias.
   - Acciones: “Exportar Excel”, “Marcar revisado”, “Descartar”.

## 5. Lógica de evaluación
1. **Normalización de texto:** minúsculas, sin tildes para matching, soporte ES/EN/PT.
2. **Keywords obligatorias (hard filter):** coincidencia flexible (mayúsculas/tildes).
   - Falta ≥1 keyword obligatoria → `No cumple`.
3. **IA (contexto):** recibe texto del CV + descripción de la vacante + keywords y responde en JSON estructurado:
   - `clasificacion`: "cumple" | "cumple_parcial" | "no_cumple"
   - `resumen`: string
   - `motivos`: [string]
   - `alertas`: [string]
   - `datos`: {nombre, email, telefono, ubicacion, idiomas}
4. **Ranking (sin pesos):**
   - 1º `Cumple`
   - 2º `Cumple parcial`
   - 3º `No cumple` / faltan keywords
   - Desempate: menos alertas / mayor coincidencia con el contexto.

## 6. Estructura del Excel (salida)
Una fila por CV, columnas:
- `archivo`
- `nombre`
- `email`
- `telefono`
- `clasificacion`
- `estado_keywords`
- `keywords_encontradas`
- `keywords_faltantes`
- `resumen`
- `motivos`
- `alertas`
- `idiomas_detectados`
- `fecha_proceso`
- `vacante`

## 7. Stack elegido
| Capa | Elección | Motivo |
|---|---|---|
| Lenguaje | Python 3.11+ | Ecosistema para PDF + IA + Excel |
| Backend | FastAPI | Simple, rápido, escalable a equipo |
| Frontend | React + Vite + TypeScript | Web intuitiva para tabla/filtros/carga masiva |
| UI | Tailwind CSS + shadcn/ui | Interfaz limpia y consistente |
| Extracción PDF | pdfplumber (+ PyMuPDF fallback) | Buen manejo de texto/columnas |
| IA (gratis/local) | Ollama + `qwen2.5:7b-instruct` | Gratis, local, privado, buen ES/EN/PT |
| Capa IA intercambiable | interfaz `LLMProvider` | Permite cambiar a Gemini/Groq API |
| Datos locales | SQLite + Excel (.xlsx) | Reabrir procesos + entrega en Excel |
| Excel | openpyxl | Generación confiable de `.xlsx` |

## 8. Arquitectura (módulos)
```text
smart-cv-filter/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/                 # processes, upload, results, export
│   │   ├── services/
│   │   │   ├── pdf_extractor.py
│   │   │   ├── keyword_filter.py
│   │   │   ├── evaluator.py
│   │   │   └── exporter.py
│   │   ├── llm/
│   │   │   ├── base.py
│   │   │   └── ollama_provider.py
│   │   ├── models/
│   │   └── db.py
│   └── requirements.txt
├── frontend/
│   └── src/
├── docs/
│   └── spec.md
├── data/                        # local, gitignored
└── output/                      # local, gitignored
```

## 9. Consideraciones
- **Rendimiento (150–200 CVs, IA local):** ~10–30 s por CV según PC. Mitigar con filtro de keywords primero, cola y barra de progreso.
- **Hardware Ollama:** recomendado 16 GB RAM (mín. 8 GB) para modelo 7B.
- **PDFs escaneados:** sin OCR no habrá texto; se marcan como "no legible" (OCR fase 2).
- **Anti-alucinación:** IA debe devolver JSON estricto y basarse en evidencia del CV.
- **Privacidad:** todo local en `data/`; incluir acción "borrar proceso".
- **Idioma mixto:** prompt y normalización preparados para ES/EN/PT.
