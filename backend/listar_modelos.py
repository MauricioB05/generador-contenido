import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

cliente = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

for modelo in cliente.models.list():
    acciones = modelo.supported_actions or []
    if "generateContent" in acciones and "flash" in modelo.name:
        print(modelo.name)