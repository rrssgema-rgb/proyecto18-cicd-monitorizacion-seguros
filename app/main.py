
import logging
import os
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.provider import ErrorProveedor, ProveedorDemo

APP_VERSION = os.getenv("APP_VERSION", "desarrollo-local")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api-seguros")

proveedor = ProveedorDemo()


class Incidencia(BaseModel):
    texto: str = Field(min_length=1, max_length=1000)


app = FastAPI(
    title="API de Clasificación de Incidencias de Seguros",
    version=APP_VERSION,
)


@app.middleware("http")
async def registrar_peticion(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    inicio = time.perf_counter()

    response = await call_next(request)

    duracion_ms = round((time.perf_counter() - inicio) * 1000, 2)
    response.headers["X-Request-ID"] = request_id

    logger.info(
        "request_id=%s version=%s metodo=%s ruta=%s "
        "estado=%s duracion_ms=%s",
        request_id,
        APP_VERSION,
        request.method,
        request.url.path,
        response.status_code,
        duracion_ms,
    )

    return response


@app.get("/health")
async def health():
    return {
        "estado": "ok",
        "version": APP_VERSION,
        "release": "v2",
        "modo": "demo",
    }


@app.post("/clasificar")
async def clasificar(incidencia: Incidencia, request: Request):
    try:
        resultado = await proveedor.clasificar(incidencia.texto)

        return {
            "version": APP_VERSION,
            "request_id": request.state.request_id,
            "modo": "demo",
            "modelo": proveedor.modelo,
            "resultado": {
                "categoria": resultado.categoria,
                "prioridad": resultado.prioridad,
                "respuesta": resultado.respuesta,
            },
        }

    except ErrorProveedor as exc:
        return JSONResponse(
            status_code=exc.estado_http,
            content={"error": exc.codigo},
        )
