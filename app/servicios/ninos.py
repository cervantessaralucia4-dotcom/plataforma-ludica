"""Lógica de negocio para la gestión e ingreso de niños."""

from typing import List, Optional

from sqlmodel import Session, select

from app.modelos import Clase, Nino

AVATARES_VALIDOS = ["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]


def normalizar_codigo(codigo: str) -> str:
    """Normaliza un código de clase eliminando espacios y pasando a mayúsculas."""
    return codigo.strip().upper()


def obtener_clase_por_codigo(sesion: Session, codigo: str) -> Optional[Clase]:
    """Busca una clase por su código normalizado."""
    codigo_norm = normalizar_codigo(codigo)
    return sesion.exec(select(Clase).where(Clase.codigo == codigo_norm)).first()


def listar_ninos_de_clase(sesion: Session, codigo: str) -> Optional[List[Nino]]:
    """Devuelve los niños de la clase ordenados por id, o None si la clase no existe."""
    clase = obtener_clase_por_codigo(sesion, codigo)
    if clase is None:
        return None
    ninos = sesion.exec(
        select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)
    ).all()
    return list(ninos)


def ingresar_nino(
    sesion: Session, codigo: str, nino_id: int, avatar: str
) -> Optional[Nino]:
    """Valida clase y niño, actualiza su avatar y devuelve el registro actualizado."""
    if avatar not in AVATARES_VALIDOS:
        raise ValueError("Avatar no válido.")
    clase = obtener_clase_por_codigo(sesion, codigo)
    if clase is None:
        return None
    nino = sesion.get(Nino, nino_id)
    if nino is None or nino.clase_id != clase.id:
        return None
    nino.avatar = avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return nino
