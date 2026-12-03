"""Rutas REST para la gestión de actividades del curso."""

from typing import List

from fastapi import APIRouter, HTTPException, Response, status

from app.esquemas import ActividadEntrada, ActividadSalida
from app.rutas.dependencias import DocenteDep, SesionDep
from app.servicios import actividades as servicio

router = APIRouter(prefix="/api/actividades", tags=["Actividades"])


@router.get("", response_model=List[ActividadSalida])
def listar_actividades(sesion: SesionDep):
    """Lista todas las actividades ordenadas por su campo orden."""
    return servicio.listar_actividades(sesion)


@router.post("", response_model=ActividadSalida, status_code=status.HTTP_201_CREATED)
def crear_actividad(datos: ActividadEntrada, sesion: SesionDep, _docente: DocenteDep):
    """Crea una nueva actividad con sus preguntas."""
    return servicio.crear_actividad(sesion, datos)


@router.get("/{actividad_id}", response_model=ActividadSalida)
def obtener_actividad(actividad_id: int, sesion: SesionDep):
    """Consulta una actividad por su identificador."""
    actividad = servicio.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Actividad no encontrada")
    return actividad


@router.put("/{actividad_id}", response_model=ActividadSalida)
def actualizar_actividad(
    actividad_id: int, datos: ActividadEntrada, sesion: SesionDep, _docente: DocenteDep
):
    """Actualiza una actividad existente y reemplaza sus preguntas."""
    actividad = servicio.actualizar_actividad(sesion, actividad_id, datos)
    if actividad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Actividad no encontrada")
    return actividad


@router.delete("/{actividad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_actividad(actividad_id: int, sesion: SesionDep, _docente: DocenteDep):
    """Elimina una actividad y sus preguntas."""
    if not servicio.eliminar_actividad(sesion, actividad_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Actividad no encontrada")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
