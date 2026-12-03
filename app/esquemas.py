"""Esquemas Pydantic para la validación y serialización de datos."""

from datetime import datetime
from typing import List, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

AvatarLiteral = Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]


class NinoSalida(BaseModel):
    """Representación pública de un niño."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    alias: str
    avatar: str


class IngresoNinoEntrada(BaseModel):
    """Datos requeridos para que un niño ingrese a su clase."""

    codigo: str = Field(min_length=1)
    nino_id: int
    avatar: AvatarLiteral



class PreguntaEntrada(BaseModel):
    """Datos requeridos para crear o actualizar una pregunta."""

    enunciado: str = Field(min_length=1)
    opciones: List[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str

    @field_validator("enunciado")
    @classmethod
    def enunciado_no_vacio(cls, valor: str) -> str:
        """Verifica que el enunciado no esté compuesto solo por espacios."""
        if not valor.strip():
            raise ValueError("El enunciado no puede estar vacío.")
        return valor

    @model_validator(mode="after")
    def respuesta_dentro_de_opciones(self) -> "PreguntaEntrada":
        """Exige que la respuesta correcta forme parte de las opciones."""
        if self.respuesta_correcta not in self.opciones:
            raise ValueError("La respuesta correcta debe estar entre las opciones.")
        return self


class PreguntaSalida(BaseModel):
    """Representación pública de una pregunta almacenada."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    enunciado: str
    opciones: List[str]
    respuesta_correcta: str


class ActividadEntrada(BaseModel):
    """Datos requeridos para crear o actualizar una actividad con sus preguntas."""

    titulo: str = Field(min_length=1)
    descripcion: str = ""
    orden: int = Field(ge=1)
    preguntas: List[PreguntaEntrada] = Field(min_length=5)

    @field_validator("titulo")
    @classmethod
    def titulo_no_vacio(cls, valor: str) -> str:
        """Verifica que el título no esté compuesto solo por espacios."""
        if not valor.strip():
            raise ValueError("El título no puede estar vacío.")
        return valor


class ActividadSalida(BaseModel):
    """Representación pública de una actividad con sus preguntas."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str
    orden: int
    preguntas: List[PreguntaSalida]


class PreguntaJugarSalida(BaseModel):
    """Pregunta visible para el niño al jugar, sin la respuesta correcta."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    enunciado: str
    opciones: List[str]


class ActividadJugarSalida(BaseModel):
    """Actividad lista para jugar con sus preguntas sin respuestas correctas."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str
    preguntas: List[PreguntaJugarSalida]


class RespuestaEntrada(BaseModel):
    """Respuesta seleccionada por el niño para una pregunta."""

    pregunta_id: int
    respuesta: str


class RespuestaSalida(BaseModel):
    """Retroalimentación inmediata al responder una pregunta."""

    correcta: bool
    respuesta_correcta: str


class IntentoEntrada(BaseModel):
    """Datos enviados al finalizar una actividad para registrar un intento."""

    actividad_id: int
    aciertos: int = Field(ge=0)
    total: int = Field(ge=1)
    duracion_segundos: int = Field(ge=0)

    @model_validator(mode="after")
    def aciertos_no_superan_total(self) -> "IntentoEntrada":
        """Verifica que la cantidad de aciertos no supere el total de preguntas."""
        if self.aciertos > self.total:
            raise ValueError("Los aciertos no pueden ser mayores que el total.")
        return self


class IntentoSalida(BaseModel):
    """Resultado de un intento registrado."""

    id: int
    actividad_id: int
    aciertos: int
    total: int
    porcentaje: float
    fecha: datetime


class DocenteIngresoEntrada(BaseModel):
    """Credenciales para el ingreso del docente."""

    usuario: str
    contrasena: str


class DocenteSalida(BaseModel):
    """Información pública del docente autenticado."""

    usuario: str


class FilaReporteSalida(BaseModel):
    """Métricas acumuladas de progreso para un niño."""

    nino_id: int
    alias: str
    avatar: str
    intentos: int
    actividades_completadas: int
    tiempo_juego_segundos: int
