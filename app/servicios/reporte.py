"""Consultas de reporte de progreso de los niños para el docente."""

from typing import Dict, List, Optional, Set

from sqlmodel import Session, select

from app.esquemas import FilaReporteSalida
from app.modelos import Intento, Nino


def obtener_reporte(sesion: Session, alias: Optional[str] = None) -> List[FilaReporteSalida]:
    """Devuelve métricas de intentos, actividades y tiempo por niño, ordenadas por alias."""
    filtro = (alias or "").strip().lower()
    ninos = sesion.exec(select(Nino).order_by(Nino.alias)).all()
    if filtro:
        ninos = [nino for nino in ninos if filtro in nino.alias.lower()]

    if not ninos:
        return []

    intentos = sesion.exec(select(Intento)).all()
    conteo_intentos: Dict[int, int] = {}
    actividades_por_nino: Dict[int, Set[int]] = {}
    tiempo_por_nino: Dict[int, int] = {}

    for intento in intentos:
        conteo_intentos[intento.nino_id] = conteo_intentos.get(intento.nino_id, 0) + 1
        actividades_por_nino.setdefault(intento.nino_id, set()).add(intento.actividad_id)
        tiempo_por_nino[intento.nino_id] = (
            tiempo_por_nino.get(intento.nino_id, 0) + intento.duracion_segundos
        )

    return [
        FilaReporteSalida(
            nino_id=nino.id,
            alias=nino.alias,
            avatar=nino.avatar,
            intentos=conteo_intentos.get(nino.id, 0),
            actividades_completadas=len(actividades_por_nino.get(nino.id, set())),
            tiempo_juego_segundos=tiempo_por_nino.get(nino.id, 0),
        )
        for nino in ninos
    ]
