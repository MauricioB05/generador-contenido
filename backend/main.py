import time
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ia import generar_contenido

app = FastAPI(title="Generador de Contenido con IA")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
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
    try:
        contenido, modelo = generar_contenido(
            solicitud.descripcion, solicitud.red_social, solicitud.tono
        )
    except Exception as e:
        print(f"❌ Error al generar: {e}")
        raise HTTPException(
            status_code=503,
            detail="El servicio de IA está ocupado en este momento. Intenta de nuevo en unos segundos.",
        )

    return {
        "contenido": contenido,
        "modelo": modelo,
        "tiempo_segundos": round(time.time() - inicio, 2),
    }   