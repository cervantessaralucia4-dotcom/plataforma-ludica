"""Lógica de negocio para la gestión de actividades y preguntas."""

from typing import Dict, List, Optional

from sqlmodel import Session, select

from app.esquemas import ActividadEntrada, ActividadSalida, PreguntaEntrada, PreguntaSalida
from app.modelos import Actividad, Pregunta


def _armar_salida(actividad: Actividad, preguntas: List[Pregunta]) -> ActividadSalida:
    """Construye el esquema de salida de una actividad con sus preguntas."""
    return ActividadSalida(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        orden=actividad.orden,
        preguntas=[PreguntaSalida.model_validate(pregunta) for pregunta in preguntas],
    )


def _guardar_preguntas(
    sesion: Session, actividad_id: int, preguntas: List[PreguntaEntrada]
) -> List[Pregunta]:
    """Inserta las preguntas asociadas a una actividad."""
    creadas: List[Pregunta] = []
    for item in preguntas:
        pregunta = Pregunta(
            enunciado=item.enunciado,
            opciones=item.opciones,
            respuesta_correcta=item.respuesta_correcta,
            actividad_id=actividad_id,
        )
        sesion.add(pregunta)
        creadas.append(pregunta)
    return creadas


def listar_actividades(sesion: Session) -> List[ActividadSalida]:
    """Devuelve todas las actividades ordenadas por su campo orden."""
    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden)).all()
    if not actividades:
        return []
    preguntas = sesion.exec(select(Pregunta).order_by(Pregunta.id)).all()
    por_actividad: Dict[int, List[Pregunta]] = {}
    for pregunta in preguntas:
        por_actividad.setdefault(pregunta.actividad_id, []).append(pregunta)
    return [
        _armar_salida(actividad, por_actividad.get(actividad.id, []))
        for actividad in actividades
    ]


def crear_actividad(sesion: Session, datos: ActividadEntrada) -> ActividadSalida:
    """Crea una actividad junto con sus preguntas."""
    actividad = Actividad(
        titulo=datos.titulo,
        descripcion=datos.descripcion,
        orden=datos.orden,
    )
    sesion.add(actividad)
    sesion.flush()
    preguntas = _guardar_preguntas(sesion, actividad.id, datos.preguntas)
    sesion.commit()
    sesion.refresh(actividad)
    for pregunta in preguntas:
        sesion.refresh(pregunta)
    return _armar_salida(actividad, preguntas)


def obtener_actividad(sesion: Session, actividad_id: int) -> Optional[ActividadSalida]:
    """Obtiene una actividad con sus preguntas o None si no existe."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None
    preguntas = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id).order_by(Pregunta.id)
    ).all()
    return _armar_salida(actividad, list(preguntas))


def actualizar_actividad(
    sesion: Session, actividad_id: int, datos: ActividadEntrada
) -> Optional[ActividadSalida]:
    """Reemplaza los datos y preguntas de una actividad existente."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None
    actividad.titulo = datos.titulo
    actividad.descripcion = datos.descripcion
    actividad.orden = datos.orden
    sesion.add(actividad)

    anteriores = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id)
    ).all()
    for pregunta in anteriores:
        sesion.delete(pregunta)

    nuevas = _guardar_preguntas(sesion, actividad_id, datos.preguntas)
    sesion.commit()
    sesion.refresh(actividad)
    for pregunta in nuevas:
        sesion.refresh(pregunta)
    return _armar_salida(actividad, nuevas)


def eliminar_actividad(sesion: Session, actividad_id: int) -> bool:
    """Elimina una actividad y todas sus preguntas asociadas."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return False
    preguntas = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id)
    ).all()
    for pregunta in preguntas:
        sesion.delete(pregunta)
    sesion.delete(actividad)
    sesion.commit()
    return True
