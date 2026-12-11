# FiltraCV

Web local e intuitiva para filtrar y priorizar CVs en PDF por vacante.

## Qué hace
- Carga masiva de CVs en PDF (150–200 por proceso).
- Filtro por **keywords obligatorias** (hard filter).
- Evaluación con **IA local** según el contexto de la vacante.
- Clasificación por candidato: `Cumple` / `Cumple parcial` / `No cumple`.
- **Resumen y motivos** por candidato.
- Exportación de resultados a **Excel (.xlsx)**.

## Stack
- **Backend:** Python 3.11+, FastAPI
- **Frontend:** React + Vite + TypeScript + Tailwind CSS
- **PDF:** pdfplumber (+ PyMuPDF fallback)
- **IA (gratis/local):** Ollama (`qwen2.5:7b-instruct`)
- **Datos:** SQLite (procesos) + exportación a Excel (openpyxl)

## Estado
🚧 En definición / MVP en construcción.

## Privacidad
Diseñado para ejecutarse **100% local**. Los CVs no se envían a servicios externos por defecto.

# Estructura inicial 
filtra-cv/
├── backend/
│   └── .gitkeep
├── frontend/
│   └── .gitkeep
├── docs/
│   └── spec.md          # la especificación que definimos
├── .gitignore
└── README.md
