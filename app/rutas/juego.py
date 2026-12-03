"""Rutas REST para jugar actividades, validar respuestas y registrar intentos."""

from fastapi import APIRouter, HTTPException, status

from app.esquemas import (
    ActividadJugarSalida,
    IntentoEntrada,
    IntentoSalida,
    RespuestaEntrada,
    RespuestaSalida,
)
from app.rutas.dependencias import NinoDep, SesionDep
from app.servicios import juego as servicio
from app.servicios import mecanica

router = APIRouter(tags=["Juego"])


@router.get("/api/actividades/{actividad_id}/jugar", response_model=ActividadJugarSalida)
def obtener_actividad_jugar(actividad_id: int, _nino: NinoDep, sesion: SesionDep):
    """Entrega las preguntas de una actividad sin revelar las respuestas correctas."""
    actividad = servicio.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.post("/api/actividades/{actividad_id}/respuestas", response_model=RespuestaSalida)
def responder_pregunta(
    actividad_id: int, datos: RespuestaEntrada, _nino: NinoDep, sesion: SesionDep
):
    """Evalúa una respuesta y entrega retroalimentación inmediata."""
    resultado = servicio.verificar_respuesta(
        sesion, actividad_id, datos.pregunta_id, datos.respuesta
    )
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La pregunta no pertenece a la actividad.",
        )
    return resultado


@router.post("/api/intentos", response_model=IntentoSalida, status_code=status.HTTP_201_CREATED)
def crear_intento(datos: IntentoEntrada, nino: NinoDep, sesion: SesionDep):
    """Guarda el intento finalizado por el niño en sesión."""
    intento = servicio.registrar_intento(sesion, nino.id, datos)
    if intento is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    mecanica.al_registrar_intento(sesion, nino.id)
    return intento


@router.get("/api/progreso")
def obtener_progreso(nino: NinoDep, sesion: SesionDep):
    """Devuelve el progreso del niño autenticado según la mecánica Niveles."""
    return mecanica.progreso(sesion, nino.id)
