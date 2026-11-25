import os

# Configuración exclusiva para pruebas (se define ANTES de importar la aplicación)
os.environ["DATABASE_URL"] = "sqlite:///./test_metricas.db"
os.environ["GEMINI_API_KEY"] = "clave-falsa-para-pruebas"
os.environ["GEMINI_MODEL"] = "modelo-principal"
os.environ["GEMINI_MODEL_RESPALDO"] = "modelo-respaldo"

import pytest


@pytest.fixture(autouse=True)
def base_de_datos_limpia():
    """Cada prueba empieza con la base de datos vacía."""
    from database import Base, motor

    Base.metadata.drop_all(motor)
    Base.metadata.create_all(motor)
    yield


def pytest_sessionfinish(session, exitstatus):
    """Al terminar, se borra la base de datos de pruebas."""
    from database import motor

    motor.dispose()
    try:
        os.remove("test_metricas.db")
    except OSError:
        pass