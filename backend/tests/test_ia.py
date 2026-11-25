import pytest
from google.genai import errors

import ia
from ia import GUIAS, ContenidoGenerado, generar_contenido, limpiar_contenido


# ---------- Utilidades ----------

def crear_contenido(subtitulos=None, ideas=None, hashtags=None):
    return ContenidoGenerado(
        subtitulos=subtitulos or ["Subtítulo uno", "Subtítulo dos", "Subtítulo tres"],
        ideas=ideas or ["Reel: idea uno", "Carrusel: idea dos", "Historia: idea tres"],
        hashtags=hashtags or ["#Zapatos", "#Barranquilla", "#Moda"],
    )


def error_503():
    return errors.APIError(
        503, {"error": {"code": 503, "message": "Modelo sobrecargado", "status": "UNAVAILABLE"}}
    )


class RespuestaFalsa:
    def __init__(self, contenido):
        self.parsed = contenido
        self.text = contenido.model_dump_json()


def simular_gemini(monkeypatch, respuestas):
    """Reemplaza la llamada a Gemini por respuestas predefinidas.
    Devuelve la lista de modelos que fueron llamados, en orden."""
    llamadas = []

    def generate_content_falso(model, contents, config):
        llamadas.append(model)
        respuesta = respuestas.pop(0)
        if isinstance(respuesta, Exception):
            raise respuesta
        return RespuestaFalsa(respuesta)

    monkeypatch.setattr(ia.cliente.models, "generate_content", generate_content_falso)
    return llamadas


# ---------- Filtro de validación (riesgo R3) ----------

def test_contenido_valido_pasa_el_filtro():
    resultado = limpiar_contenido(crear_contenido(), GUIAS["Instagram"])
    assert resultado is not None
    assert len(resultado.subtitulos) == 3


def test_hashtag_con_texto_extra_se_limpia():
    bruto = crear_contenido(
        hashtags=["#CalzadoColombiano Critics Choice Awards 2024 preview", "#Zapatos", "#Moda"]
    )
    resultado = limpiar_contenido(bruto, GUIAS["Instagram"])
    assert resultado.hashtags == ["#CalzadoColombiano", "#Zapatos", "#Moda"]


def test_caracteres_chinos_en_hashtags_se_eliminan():
    bruto = crear_contenido(hashtags=["#Zapatos嬉", "#Moda嬉", "#Barranquilla嬉"])
    resultado = limpiar_contenido(bruto, GUIAS["Instagram"])
    assert resultado.hashtags == ["#Zapatos", "#Moda", "#Barranquilla"]


def test_hashtags_con_tildes_y_enie_se_conservan():
    bruto = crear_contenido(hashtags=["#Diseño", "#Calzado", "#Pequeños"])
    resultado = limpiar_contenido(bruto, GUIAS["Instagram"])
    assert resultado.hashtags == ["#Diseño", "#Calzado", "#Pequeños"]


def test_otro_alfabeto_en_subtitulo_rechaza_la_respuesta():
    bruto = crear_contenido(subtitulos=["Hola 嬉", "Subtítulo dos", "Subtítulo tres"])
    assert limpiar_contenido(bruto, GUIAS["Instagram"]) is None


def test_emojis_en_subtitulos_son_permitidos():
    bruto = crear_contenido(subtitulos=["Pan calientito 🥖☕", "Subtítulo dos", "Subtítulo tres"])
    assert limpiar_contenido(bruto, GUIAS["Instagram"]) is not None


def test_hashtags_repetidos_se_eliminan():
    bruto = crear_contenido(hashtags=["#Moda", "#moda", "#Zapatos", "#Barranquilla"])
    resultado = limpiar_contenido(bruto, GUIAS["Instagram"])
    assert resultado.hashtags == ["#Moda", "#Zapatos", "#Barranquilla"]


def test_subtitulo_mayor_a_280_caracteres_en_x_rechaza():
    bruto = crear_contenido(subtitulos=["a" * 281, "Subtítulo dos", "Subtítulo tres"])
    assert limpiar_contenido(bruto, GUIAS["X"]) is None


def test_cantidad_de_hashtags_respeta_la_red_social():
    bruto = crear_contenido(hashtags=[f"#Etiqueta{i}" for i in range(12)])
    resultado = limpiar_contenido(bruto, GUIAS["X"])
    assert len(resultado.hashtags) == GUIAS["X"]["hashtags"]


def test_menos_de_tres_ideas_rechaza_la_respuesta():
    bruto = crear_contenido(ideas=["Solo una idea"])
    assert limpiar_contenido(bruto, GUIAS["Instagram"]) is None


# ---------- Reintentos y modelo de respaldo (riesgo R1) ----------

def test_usa_el_modelo_principal_si_responde_bien(monkeypatch):
    llamadas = simular_gemini(monkeypatch, [crear_contenido()])
    contenido, modelo = generar_contenido("Tienda de zapatos", "Instagram", "Cercano")
    assert modelo == "modelo-principal"
    assert llamadas == ["modelo-principal"]


def test_reintenta_si_el_contenido_es_invalido(monkeypatch):
    malo = crear_contenido(subtitulos=["Texto con 嬉", "Dos", "Tres"])
    llamadas = simular_gemini(monkeypatch, [malo, crear_contenido()])
    contenido, modelo = generar_contenido("Tienda de zapatos", "Instagram", "Cercano")
    assert modelo == "modelo-principal"
    assert llamadas == ["modelo-principal", "modelo-principal"]


def test_usa_el_respaldo_si_el_principal_falla(monkeypatch):
    llamadas = simular_gemini(monkeypatch, [error_503(), crear_contenido()])
    contenido, modelo = generar_contenido("Tienda de zapatos", "Instagram", "Cercano")
    assert modelo == "modelo-respaldo"
    assert llamadas == ["modelo-principal", "modelo-respaldo"]


def test_lanza_error_si_todos_los_modelos_fallan(monkeypatch):
    simular_gemini(monkeypatch, [error_503(), error_503()])
    with pytest.raises(RuntimeError):
        generar_contenido("Tienda de zapatos", "Instagram", "Cercano")