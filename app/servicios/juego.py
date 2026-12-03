"""Lógica de negocio para el desarrollo de actividades y registro de intentos."""

from typing import Optional

from sqlmodel import Session, select

from app.esquemas import (
    ActividadJugarSalida,
    IntentoEntrada,
    IntentoSalida,
    PreguntaJugarSalida,
    RespuestaSalida,
)
from app.modelos import Actividad, Intento, Pregunta
from app.servicios.fechas import ahora_colombia


def obtener_actividad_para_jugar(
    sesion: Session, actividad_id: int
) -> Optional[ActividadJugarSalida]:
    """Obtiene una actividad y sus preguntas sin incluir respuestas correctas."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None
    preguntas = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id).order_by(Pregunta.id)
    ).all()
    return ActividadJugarSalida(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        preguntas=[PreguntaJugarSalida.model_validate(pregunta) for pregunta in preguntas],
    )


def verificar_respuesta(
    sesion: Session, actividad_id: int, pregunta_id: int, respuesta: str
) -> Optional[RespuestaSalida]:
    """Verifica si la respuesta dada a una pregunta de la actividad es correcta."""
    pregunta = sesion.get(Pregunta, pregunta_id)
    if pregunta is None or pregunta.actividad_id != actividad_id:
        return None
    return RespuestaSalida(
        correcta=respuesta == pregunta.respuesta_correcta,
        respuesta_correcta=pregunta.respuesta_correcta,
    )


def registrar_intento(
    sesion: Session, nino_id: int, datos: IntentoEntrada
) -> Optional[IntentoSalida]:
    """Registra el intento finalizado por el niño y devuelve el resultado."""
    actividad = sesion.get(Actividad, datos.actividad_id)
    if actividad is None:
        return None
    intento = Intento(
        nino_id=nino_id,
        actividad_id=datos.actividad_id,
        aciertos=datos.aciertos,
        total=datos.total,
        duracion_segundos=datos.duracion_segundos,
        fecha=ahora_colombia(),
    )
    sesion.add(intento)
    sesion.commit()
    sesion.refresh(intento)
    porcentaje = round((intento.aciertos / intento.total) * 100, 2)
    return IntentoSalida(
        id=intento.id,
        actividad_id=intento.actividad_id,
        aciertos=intento.aciertos,
        total=intento.total,
        porcentaje=porcentaje,
        fecha=intento.fecha,
    )
