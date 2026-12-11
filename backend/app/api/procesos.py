from __future__ import annotations

import asyncio
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.llm.ollama_provider import OllamaProvider
from app.models.schemas import (
    EstadoProceso,
    Proceso,
    ProcesoCreate,
    ResultadoCandidato,
)
from app.services.evaluator import evaluar_candidato
from app.services.exporter import exportar_proceso_excel

router = APIRouter(prefix="/api/procesos", tags=["procesos"])

# Almacenamiento en memoria (MVP local, un solo usuario).
# TODO: persistir en SQLite para reabrir procesos.
PROCESOS: dict[str, Proceso] = {}
RUTAS_CVS: dict[str, list[Path]] = {}

BASE_DATA = Path(__file__).resolve().parents[3] / "data"
BASE_OUTPUT = Path(__file__).resolve().parents[3] / "output"


def _obtener_proceso(proceso_id: str) -> Proceso:
    proceso = PROCESOS.get(proceso_id)
    if not proceso:
        raise HTTPException(status_code=404, detail="Proceso no encontrado")
    return proceso


@router.post("", response_model=Proceso)
def crear_proceso(payload: ProcesoCreate) -> Proceso:
    proceso_id = str(uuid.uuid4())
    proceso = Proceso(
        id=proceso_id,
        vacante=payload.vacante,
        creado_en=datetime.now(),
    )
    PROCESOS[proceso_id] = proceso
    RUTAS_CVS[proceso_id] = []
    (BASE_DATA / "uploads" / proceso_id).mkdir(parents=True, exist_ok=True)
    return proceso


@router.get("", response_model=list[Proceso])
def listar_procesos() -> list[Proceso]:
    return sorted(PROCESOS.values(), key=lambda p: p.creado_en, reverse=True)


@router.get("/{proceso_id}", response_model=Proceso)
def obtener_proceso(proceso_id: str) -> Proceso:
    return _obtener_proceso(proceso_id)


@router.post("/{proceso_id}/cvs")
async def subir_cvs(proceso_id: str, archivos: list[UploadFile] = File(...)) -> dict:
    proceso = _obtener_proceso(proceso_id)
    carpeta = BASE_DATA / "uploads" / proceso_id
    carpeta.mkdir(parents=True, exist_ok=True)

    guardados: list[str] = []
    for archivo in archivos:
        if not archivo.filename or not archivo.filename.lower().endswith(".pdf"):
            continue
        destino = carpeta / Path(archivo.filename).name
        contenido = await archivo.read()
        destino.write_bytes(contenido)
        RUTAS_CVS.setdefault(proceso_id, []).append(destino)
        guardados.append(destino.name)

    proceso.total = len(RUTAS_CVS.get(proceso_id, []))
    return {"proceso_id": proceso_id, "archivos_guardados": guardados, "total": proceso.total}


@router.post("/{proceso_id}/procesar", response_model=EstadoProceso)
async def procesar(proceso_id: str, background_tasks: BackgroundTasks) -> EstadoProceso:
    proceso = _obtener_proceso(proceso_id)
    rutas = RUTAS_CVS.get(proceso_id, [])
    if not rutas:
        raise HTTPException(status_code=400, detail="No hay CVs cargados para este proceso")

    if proceso.estado == "procesando":
        raise HTTPException(status_code=409, detail="El proceso ya se está ejecutando")

    proceso.estado = "procesando"
    proceso.procesados = 0
    proceso.total = len(rutas)
    proceso.resultados = []
    background_tasks.add_task(_ejecutar_procesamiento, proceso_id)
    return _estado(proceso)


@router.get("/{proceso_id}/estado", response_model=EstadoProceso)
def estado_proceso(proceso_id: str) -> EstadoProceso:
    return _estado(_obtener_proceso(proceso_id))


@router.get("/{proceso_id}/resultados", response_model=list[ResultadoCandidato])
def resultados_proceso(proceso_id: str) -> list[ResultadoCandidato]:
    proceso = _obtener_proceso(proceso_id)
    return _ordenar_resultados(proceso.resultados)


@router.get("/{proceso_id}/exportar")
def exportar_excel(proceso_id: str):
    proceso = _obtener_proceso(proceso_id)
    if not proceso.resultados:
        raise HTTPException(status_code=400, detail="El proceso no tiene resultados para exportar")
    ruta = exportar_proceso_excel(proceso, BASE_OUTPUT)
    return FileResponse(
        path=ruta,
        filename=ruta.name,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


def _estado(proceso: Proceso) -> EstadoProceso:
    archivo_actual = None
    if proceso.estado == "procesando" and proceso.procesados < len(RUTAS_CVS.get(proceso.id, [])):
        rutas = RUTAS_CVS.get(proceso.id, [])
        if proceso.procesados < len(rutas):
            archivo_actual = rutas[proceso.procesados].name
    return EstadoProceso(
        proceso_id=proceso.id,
        estado=proceso.estado,
        total=proceso.total,
        procesados=proceso.procesados,
        archivo_actual=archivo_actual,
    )


def _ordenar_resultados(resultados: list[ResultadoCandidato]) -> list[ResultadoCandidato]:
    prioridad = {"cumple": 0, "cumple_parcial": 1, "no_cumple": 2, "error": 3}
    return sorted(resultados, key=lambda r: (prioridad.get(r.clasificacion, 9), len(r.alertas)))


async def _ejecutar_procesamiento(proceso_id: str) -> None:
    proceso = PROCESOS.get(proceso_id)
    if not proceso:
        return

    llm = OllamaProvider()  # MVP: proveedor por defecto; luego configurable por proceso
    rutas = list(RUTAS_CVS.get(proceso_id, []))

    try:
        for ruta in rutas:
            if proceso.estado == "cancelado":
                break
            resultado = await evaluar_candidato(ruta, proceso.vacante, llm)
            proceso.resultados.append(resultado)
            proceso.procesados += 1
            # Cede control al event loop para que los endpoints de estado respondan.
            await asyncio.sleep(0)

        if proceso.estado != "cancelado":
            proceso.estado = "completado"
            proceso.resultados = _ordenar_resultados(proceso.resultados)
    except Exception:
        proceso.estado = "error"
