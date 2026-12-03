"""Modelos de datos del MVP con SQLModel."""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import JSON, Column, DateTime
from sqlmodel import Field, SQLModel

from app.servicios.fechas import ahora_colombia


class Clase(SQLModel, table=True):
    """Grupo escolar identificado con un código único de 6 caracteres."""

    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    codigo: str = Field(max_length=6, unique=True, index=True)


class Nino(SQLModel, table=True):
    """Estudiante registrado en una clase sin correo electrónico."""

    id: Optional[int] = Field(default=None, primary_key=True)
    alias: str
    avatar: str
    clase_id: int = Field(foreign_key="clase.id")


class Actividad(SQLModel, table=True):
    """Nivel o actividad del curso con orden secuencial."""

    id: Optional[int] = Field(default=None, primary_key=True)
    titulo: str
    descripcion: str = Field(default="")
    orden: int


class Pregunta(SQLModel, table=True):
    """Pregunta de selección múltiple perteneciente a una actividad."""

    id: Optional[int] = Field(default=None, primary_key=True)
    enunciado: str
    opciones: List[str] = Field(sa_column=Column(JSON))
    respuesta_correcta: str
    actividad_id: int = Field(foreign_key="actividad.id")


class Intento(SQLModel, table=True):
    """Registro de finalización de una actividad por parte de un niño."""

    id: Optional[int] = Field(default=None, primary_key=True)
    nino_id: int = Field(foreign_key="nino.id")
    actividad_id: int = Field(foreign_key="actividad.id")
    aciertos: int
    total: int
    duracion_segundos: int
    fecha: datetime = Field(default_factory=ahora_colombia, sa_column=Column(DateTime))


class Docente(SQLModel, table=True):
    """Docente autorizado para gestionar actividades y consultar reportes."""

    id: Optional[int] = Field(default=None, primary_key=True)
    usuario: str = Field(unique=True, index=True)
    hash_contrasena: str


__all__ = ["Clase", "Nino", "Actividad", "Pregunta", "Intento", "Docente"]
