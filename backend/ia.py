import os
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from pydantic import BaseModel

load_dotenv()

cliente = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(timeout=30000),  # 30 segundos por intento
)

# Modelo principal y de respaldo (si el primero falla, se intenta con el segundo)
MODELOS = [m for m in [os.getenv("GEMINI_MODEL"), os.getenv("GEMINI_MODEL_RESPALDO")] if m]


class ContenidoGenerado(BaseModel):
    subtitulos: list[str]
    ideas: list[str]
    hashtags: list[str]


INSTRUCCIONES = """Eres un experto en marketing digital que ayuda a emprendedores y MiPymes de Colombia.
Escribes en español colombiano, natural y cercano, sin exagerar.

Reglas:
- Genera exactamente 3 subtítulos, 3 ideas de contenido y 10 hashtags.
- Adapta la longitud y el estilo a la red social indicada. Para X, cada subtítulo debe tener máximo 280 caracteres.
- Cada subtítulo debe terminar con una invitación a la acción (comentar, visitar, escribir, etc.).
- Cada idea debe indicar un formato (reel, carrusel, historia o post) y explicar brevemente de qué trata.
- Los hashtags deben empezar con #, sin espacios ni tildes, mezclando populares y de nicho.
- No inventes precios, direcciones, teléfonos ni datos que el usuario no haya dado.
- No generes contenido ofensivo, engañoso ni discriminatorio."""


def generar_contenido(descripcion: str, red_social: str, tono: str) -> tuple[ContenidoGenerado, str]:
    prompt = f"Negocio o tema: {descripcion}\nRed social: {red_social}\nTono: {tono}"
    ultimo_error = None

    for modelo in MODELOS:
        try:
            respuesta = cliente.models.generate_content(
                model=modelo,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=INSTRUCCIONES,
                    response_mime_type="application/json",
                    response_schema=ContenidoGenerado,
                ),
            )
            contenido = respuesta.parsed or ContenidoGenerado.model_validate_json(respuesta.text)
            return contenido, modelo
        except errors.APIError as e:
            ultimo_error = e
            print(f"⚠️ Falló el modelo {modelo}: {e}")

    raise RuntimeError(f"Ningún modelo respondió. Último error: {ultimo_error}")