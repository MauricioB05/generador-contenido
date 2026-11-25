import csv
import io
import time
import os
from collections import Counter
from statistics import mean
from typing import Literal

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select

from database import RegistroGeneracion, SesionLocal, guardar_registro
from ia import generar_contenido

app = FastAPI(title="Generador de Contenido con IA")

ORIGENES_PERMITIDOS = ["http://localhost:5173", "http://127.0.0.1:5173"]
if os.getenv("FRONTEND_URL"):
    ORIGENES_PERMITIDOS.append(os.getenv("FRONTEND_URL").rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGENES_PERMITIDOS,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SolicitudContenido(BaseModel):
    descripcion: str = Field(min_length=5, max_length=500, examples=["Panadería artesanal en Barranquilla"])
    red_social: Literal["Instagram", "Facebook", "TikTok", "X", "LinkedIn"] = "Instagram"
    tono: Literal["Cercano", "Profesional", "Divertido", "Inspirador"] = "Cercano"


@app.get("/")
def inicio():
    return {"mensaje": "El backend está funcionando"}


@app.get("/salud")
def salud():
    return {"estado": "ok"}


@app.post("/generar")
def generar(solicitud: SolicitudContenido):
    inicio = time.time()
    # No se guarda el texto del usuario, solo su longitud (Ley 1581 / riesgo R5)
    registro = {
        "red_social": solicitud.red_social,
        "tono": solicitud.tono,
        "longitud_descripcion": len(solicitud.descripcion),
    }

    try:
        contenido, modelo = generar_contenido(
            solicitud.descripcion, solicitud.red_social, solicitud.tono
        )
    except Exception as e:
        print(f"❌ Error al generar: {e}")
        guardar_registro(
            **registro,
            exito=False,
            modelo=None,
            tiempo_segundos=round(time.time() - inicio, 2),
            error=str(e)[:300],
        )
        raise HTTPException(
            status_code=503,
            detail="El servicio de IA está ocupado en este momento. Intenta de nuevo en unos segundos.",
        )

    tiempo = round(time.time() - inicio, 2)
    guardar_registro(**registro, exito=True, modelo=modelo, tiempo_segundos=tiempo, error=None)

    return {"contenido": contenido, "modelo": modelo, "tiempo_segundos": tiempo}

def verificar_token(token: str):
    """En producción, /metricas solo responde con el token correcto."""
    esperado = os.getenv("METRICAS_TOKEN")
    if esperado and token != esperado:
        raise HTTPException(status_code=401, detail="No autorizado")

@app.get("/metricas")
def metricas(token: str = ""):
    verificar_token(token)
    with SesionLocal() as sesion:
        registros = sesion.scalars(select(RegistroGeneracion)).all()

    total = len(registros)
    if total == 0:
        return {"total": 0, "mensaje": "Aún no hay generaciones registradas"}

    exitosos = [r for r in registros if r.exito]
    tiempos = [r.tiempo_segundos for r in exitosos]

    return {
        "total": total,
        "exitosos": len(exitosos),
        "fallidos": total - len(exitosos),
        "tasa_error_porcentaje": round((total - len(exitosos)) / total * 100, 2),
        "tiempo_promedio_segundos": round(mean(tiempos), 2) if tiempos else None,
        "tiempo_minimo_segundos": min(tiempos) if tiempos else None,
        "tiempo_maximo_segundos": max(tiempos) if tiempos else None,
        "por_modelo": Counter(r.modelo for r in exitosos),
        "por_red_social": Counter(r.red_social for r in registros),
    }


@app.get("/metricas/csv")
def metricas_csv(token: str = ""):
    verificar_token(token)
    with SesionLocal() as sesion:
        registros = sesion.scalars(select(RegistroGeneracion)).all()

    salida = io.StringIO()
    escritor = csv.writer(salida, delimiter=";")
    escritor.writerow(
        ["id", "fecha", "red_social", "tono", "longitud_descripcion", "exito", "modelo", "tiempo_segundos", "error"]
    )
    for r in registros:
        escritor.writerow(
            [r.id, r.fecha.strftime("%Y-%m-%d %H:%M:%S"), r.red_social, r.tono,
             r.longitud_descripcion, "si" if r.exito else "no", r.modelo or "",
             str(r.tiempo_segundos).replace(".", ","), r.error or ""]
        )

    return Response(
        content="\ufeff" + salida.getvalue(),  # \ufeff para que Excel muestre bien las tildes
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=metricas.csv"},
    )