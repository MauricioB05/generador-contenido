import os
import re
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from pydantic import BaseModel

load_dotenv()

cliente = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(timeout=30000),  # 30 segundos por intento
)

# Modelo principal y de respaldo
MODELOS = [m for m in [os.getenv("GEMINI_MODEL"), os.getenv("GEMINI_MODEL_RESPALDO")] if m]
INTENTOS_POR_MODELO = 2


class ContenidoGenerado(BaseModel):
    subtitulos: list[str]
    ideas: list[str]
    hashtags: list[str]


# Indicaciones específicas para cada red social
GUIAS = {
    "Instagram": {
        "estilo": "Subtítulos visuales y cercanos, con emojis moderados. Ideas en formato reel, carrusel o historia.",
        "hashtags": 10,
        "limite": 2200,
    },
    "Facebook": {
        "estilo": "Textos un poco más explicativos, pensados para la comunidad local y para compartir. Ideas en formato post con foto, video o álbum.",
        "hashtags": 5,
        "limite": 2200,
    },
    "TikTok": {
        "estilo": "Subtítulos muy cortos y con gancho en la primera frase. Ideas solo en formato de video corto, aprovechando tendencias o retos.",
        "hashtags": 5,
        "limite": 2200,
    },
    "X": {
        "estilo": "Subtítulos directos y conversacionales de máximo 280 caracteres. Ideas en formato post corto, hilo o encuesta.",
        "hashtags": 3,
        "limite": 280,
    },
    "LinkedIn": {
        "estilo": "Tono profesional y pocos emojis. Enfócate en la historia del negocio, el equipo, logros, alianzas o aprendizajes, no en la venta directa. Ideas en formato post de texto, carrusel tipo documento o artículo.",
        "hashtags": 5,
        "limite": 3000,
    },
}

INSTRUCCIONES = """Eres un experto en marketing digital que ayuda a emprendedores y MiPymes de Colombia.
Escribes en español colombiano, natural y cercano, sin exagerar.

Reglas:
- Genera exactamente 3 subtítulos y 3 ideas de contenido.
- Sigue las indicaciones específicas de la red social que te den.
- Cada subtítulo debe terminar con una invitación a la acción (comentar, visitar, escribir, etc.).
- Cada idea debe indicar su formato y explicar brevemente de qué trata.
- Cada hashtag debe ser UNA sola palabra que empiece con #, sin espacios ni tildes, mezclando populares y de nicho.
- No inventes precios, direcciones, teléfonos ni datos que el usuario no haya dado.
- No generes contenido ofensivo, engañoso ni discriminatorio.
- Responde únicamente con el contenido pedido, sin explicaciones, notas ni texto en otro idioma."""

# Solo letras del español, números y guion bajo (evita caracteres de otros alfabetos)
PATRON_HASHTAG = re.compile(r"#[A-Za-z0-9_ÁÉÍÓÚÜÑáéíóúüñ]+")

# Alfabetos ajenos al español: chino, japonés, coreano, cirílico y árabe
PATRON_OTROS_ALFABETOS = re.compile(
    r"[\u0400-\u04FF\u0600-\u06FF\u3040-\u30FF\u3400-\u4DBF\u4E00-\u9FFF\uAC00-\uD7AF]"
)


def limpiar_contenido(bruto: ContenidoGenerado, guia: dict) -> ContenidoGenerado | None:
    """Filtro de validación de salidas (mitigación del riesgo R3).
    Devuelve el contenido limpio, o None si no cumple los requisitos."""
    subtitulos = [s.strip() for s in bruto.subtitulos if s.strip()]
    ideas = [i.strip() for i in bruto.ideas if i.strip()]

    # Rechazar si hay caracteres de otros alfabetos en subtítulos o ideas
    for texto in subtitulos + ideas:
        if PATRON_OTROS_ALFABETOS.search(texto):
            return None

    # Descartar subtítulos que superen el límite de la red social
    subtitulos = [s for s in subtitulos if len(s) <= guia["limite"]]

    # Extraer solo hashtags válidos (descarta texto extra y caracteres extraños) y quitar repetidos
    hashtags = []
    for texto in bruto.hashtags:
        for hashtag in PATRON_HASHTAG.findall(texto):
            if len(hashtag) > 2 and hashtag.lower() not in [h.lower() for h in hashtags]:
                hashtags.append(hashtag)

    if len(subtitulos) < 3 or len(ideas) < 3 or len(hashtags) < 3:
        return None

    return ContenidoGenerado(
        subtitulos=subtitulos[:3],
        ideas=ideas[:3],
        hashtags=hashtags[: guia["hashtags"]],
    )


def generar_contenido(descripcion: str, red_social: str, tono: str) -> tuple[ContenidoGenerado, str]:
    guia = GUIAS[red_social]
    prompt = (
        f"Negocio o tema: {descripcion}\n"
        f"Red social: {red_social}\n"
        f"Tono: {tono}\n"
        f"Indicaciones para {red_social}: {guia['estilo']}\n"
        f"Cantidad de hashtags: {guia['hashtags']}"
    )
    ultimo_error = None

    for modelo in MODELOS:
        for intento in range(1, INTENTOS_POR_MODELO + 1):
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
                bruto = respuesta.parsed or ContenidoGenerado.model_validate_json(respuesta.text)
                limpio = limpiar_contenido(bruto, guia)
                if limpio:
                    return limpio, modelo

                ultimo_error = "contenido inválido"
                print(f"⚠️ {modelo} devolvió contenido inválido (intento {intento})")

            except errors.APIError as e:
                # Error del servicio (503, límite, etc.): pasar al siguiente modelo
                ultimo_error = e
                print(f"⚠️ Falló el modelo {modelo}: {e}")
                break
            except ValueError as e:
                # El JSON no tenía la estructura esperada: reintentar
                ultimo_error = e
                print(f"⚠️ {modelo} devolvió JSON inválido (intento {intento})")

    raise RuntimeError(f"Ningún modelo respondió correctamente. Último error: {ultimo_error}")