"""Reglas de la mecánica Niveles (desbloqueo progresivo con 80 % de aciertos)."""

from typing import Dict, List

from sqlmodel import Session, select

from app.modelos import Actividad, Intento

UMBRAL_DESBLOQUEO = 80.0


def niveles_abiertos(sesion: Session, nino_id: int) -> List[int]:
    """Devuelve en orden los números de orden de las actividades abiertas para el niño."""
    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden)).all()
    if not actividades:
        return []

    intentos = sesion.exec(select(Intento).where(Intento.nino_id == nino_id)).all()
    mejor_por_actividad: Dict[int, float] = {}
    for intento in intentos:
        if intento.total <= 0:
            continue
        porcentaje = (intento.aciertos / intento.total) * 100.0
        actual = mejor_por_actividad.get(intento.actividad_id, 0.0)
        if porcentaje > actual:
            mejor_por_actividad[intento.actividad_id] = porcentaje

    abiertos = [actividades[0].orden]
    for indice in range(len(actividades) - 1):
        actividad_actual = actividades[indice]
        if mejor_por_actividad.get(actividad_actual.id, 0.0) >= UMBRAL_DESBLOQUEO:
            abiertos.append(actividades[indice + 1].orden)
        else:
            break
    return abiertos


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Gancho ejecutado al registrar un intento (sin estado adicional en Niveles)."""
    return None


def progreso(sesion: Session, nino_id: int) -> Dict[str, List[int]]:
    """Devuelve el progreso del niño según la mecánica Niveles."""
    return {"niveles_abiertos": niveles_abiertos(sesion, nino_id)}
