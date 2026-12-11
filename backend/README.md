# Backend (FastAPI)

## Requisitos
- Python 3.11+
- Ollama instalado y corriendo (`ollama serve`)
- Modelo descargado: `ollama pull qwen2.5:7b-instruct`

## Ejecutar en local
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API: http://localhost:8000  
Docs: http://localhost:8000/docs

## Endpoints principales (MVP)
- `POST /api/procesos` — crear proceso (vacante + keywords)
- `POST /api/procesos/{id}/cvs` — subir CVs PDF (multipart)
- `POST /api/procesos/{id}/procesar` — iniciar procesamiento (background)
- `GET /api/procesos/{id}/estado` — progreso (polling)
- `GET /api/procesos/{id}/resultados` — resultados ordenados
- `GET /api/procesos/{id}/exportar` — descargar Excel
