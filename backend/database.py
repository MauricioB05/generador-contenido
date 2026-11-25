import os
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import DateTime, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

load_dotenv()

# En desarrollo se usa un archivo SQLite; al desplegar se puede cambiar por PostgreSQL
URL_BD = os.getenv("DATABASE_URL", "sqlite:///./metricas.db")

# Render entrega la URL como postgres:// o postgresql://; SQLAlchemy necesita saber qué conector usar
if URL_BD.startswith("postgres://"):
    URL_BD = URL_BD.replace("postgres://", "postgresql+psycopg://", 1)
elif URL_BD.startswith("postgresql://"):
    URL_BD = URL_BD.replace("postgresql://", "postgresql+psycopg://", 1)
    

motor = create_engine(
    URL_BD,
    connect_args={"check_same_thread": False} if URL_BD.startswith("sqlite") else {},
)
SesionLocal = sessionmaker(bind=motor)


class Base(DeclarativeBase):
    pass


class RegistroGeneracion(Base):
    __tablename__ = "registros_generacion"

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    red_social: Mapped[str] = mapped_column(String(20))
    tono: Mapped[str] = mapped_column(String(20))
    longitud_descripcion: Mapped[int]
    exito: Mapped[bool]
    modelo: Mapped[str | None] = mapped_column(String(60))
    tiempo_segundos: Mapped[float]
    error: Mapped[str | None] = mapped_column(String(300))


# Crea la tabla si no existe
Base.metadata.create_all(motor)


def guardar_registro(**datos):
    with SesionLocal() as sesion:
        sesion.add(RegistroGeneracion(**datos))
        sesion.commit()