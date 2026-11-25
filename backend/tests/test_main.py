from fastapi.testclient import TestClient

import main
from ia import ContenidoGenerado

cliente = TestClient(main.app)

CONTENIDO = ContenidoGenerado(
    subtitulos=["Uno", "Dos", "Tres"],
    ideas=["Idea uno", "Idea dos", "Idea tres"],
    hashtags=["#Zapatos", "#Moda", "#Barranquilla"],
)
SOLICITUD = {
    "descripcion": "Tienda de zapatos en Barranquilla",
    "red_social": "Instagram",
    "tono": "Cercano",
}


def ia_exitosa(monkeypatch):
    monkeypatch.setattr(main, "generar_contenido", lambda d, r, t: (CONTENIDO, "modelo-principal"))


def ia_caida(monkeypatch):
    def falla(d, r, t):
        raise RuntimeError("Ningún modelo respondió")

    monkeypatch.setattr(main, "generar_contenido", falla)


def test_backend_responde():
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200


def test_generar_devuelve_contenido(monkeypatch):
    ia_exitosa(monkeypatch)
    respuesta = cliente.post("/generar", json=SOLICITUD)
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert len(datos["contenido"]["subtitulos"]) == 3
    assert datos["modelo"] == "modelo-principal"
    assert "tiempo_segundos" in datos


def test_descripcion_muy_corta_es_rechazada():
    respuesta = cliente.post("/generar", json={**SOLICITUD, "descripcion": "ab"})
    assert respuesta.status_code == 422


def test_red_social_no_permitida_es_rechazada():
    respuesta = cliente.post("/generar", json={**SOLICITUD, "red_social": "MySpace"})
    assert respuesta.status_code == 422


def test_falla_de_la_ia_devuelve_503(monkeypatch):
    ia_caida(monkeypatch)
    respuesta = cliente.post("/generar", json=SOLICITUD)
    assert respuesta.status_code == 503


def test_generacion_exitosa_queda_registrada(monkeypatch):
    ia_exitosa(monkeypatch)
    cliente.post("/generar", json=SOLICITUD)
    metricas = cliente.get("/metricas").json()
    assert metricas["total"] == 1
    assert metricas["exitosos"] == 1
    assert metricas["tasa_error_porcentaje"] == 0


def test_generacion_fallida_queda_registrada(monkeypatch):
    ia_caida(monkeypatch)
    cliente.post("/generar", json=SOLICITUD)
    metricas = cliente.get("/metricas").json()
    assert metricas["fallidos"] == 1
    assert metricas["tasa_error_porcentaje"] == 100


def test_no_se_guarda_el_texto_del_usuario(monkeypatch):
    """Verifica el cumplimiento de la Ley 1581 (riesgo R5)."""
    ia_exitosa(monkeypatch)
    cliente.post("/generar", json=SOLICITUD)
    csv = cliente.get("/metricas/csv").text
    assert SOLICITUD["descripcion"] not in csv


def test_metricas_sin_datos():
    assert cliente.get("/metricas").json()["total"] == 0


def test_csv_se_descarga():
    respuesta = cliente.get("/metricas/csv")
    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"].startswith("text/csv")