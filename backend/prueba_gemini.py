import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

cliente = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(timeout=60000),  # 60 segundos (en milisegundos)
)

print(f"Enviando solicitud al modelo {os.getenv('GEMINI_MODEL')}...")
inicio = time.time()

respuesta = cliente.models.generate_content(
    model=os.getenv("GEMINI_MODEL"),
    contents="Escribe un subtítulo corto para Instagram de una panadería en Barranquilla, con 3 hashtags.",
)

print(f"Respuesta recibida en {time.time() - inicio:.1f} segundos:\n")
print(respuesta.text)