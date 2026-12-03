"""Lógica de negocio para el registro y autenticación de docentes."""

from typing import Optional

from sqlmodel import Session, select

from app.modelos import Docente
from app.servicios.seguridad import generar_hash, verificar_contrasena


def crear_docente(sesion: Session, usuario: str, contrasena: str) -> Docente:
    """Crea un docente almacenando únicamente el hash seguro de su contraseña."""
    docente = Docente(
        usuario=usuario,
        hash_contrasena=generar_hash(contrasena),
    )
    sesion.add(docente)
    sesion.commit()
    sesion.refresh(docente)
    return docente


def autenticar(sesion: Session, usuario: str, contrasena: str) -> Optional[Docente]:
    """Valida usuario y contraseña del docente; devuelve None si no coinciden."""
    docente = sesion.exec(select(Docente).where(Docente.usuario == usuario)).first()
    if docente is None:
        return None
    if not verificar_contrasena(contrasena, docente.hash_contrasena):
        return None
    return docente
