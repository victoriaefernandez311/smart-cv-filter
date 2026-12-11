from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.procesos import router as procesos_router

app = FastAPI(
    title="Smart CV Filter API",
    description="API local para filtrar y priorizar CVs por vacante.",
    version="0.1.0",
)

# CORS para frontend local (Vite)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(procesos_router)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}
