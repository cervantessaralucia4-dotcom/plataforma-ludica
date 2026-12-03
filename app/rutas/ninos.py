"""Rutas REST para la entrada y sesión de niños."""

from typing import List

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.esquemas import IngresoNinoEntrada, NinoSalida
from app.rutas.dependencias import NinoDep, SesionDep
from app.servicios import ninos as servicio

router = APIRouter(tags=["Niños"])


@router.get("/api/clases/{codigo}/ninos", response_model=List[NinoSalida])
def listar_ninos_clase(codigo: str, sesion: SesionDep):
    """Lista los niños de una clase ordenados por identificador."""
    ninos = servicio.listar_ninos_de_clase(sesion, codigo)
    if ninos is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Código de clase no encontrado.",
        )
    return [NinoSalida.model_validate(nino) for nino in ninos]


@router.post("/api/ingreso", response_model=NinoSalida)
def ingresar(datos: IngresoNinoEntrada, request: Request, sesion: SesionDep):
    """Guarda el avatar seleccionado y abre la sesión del niño."""
    nino = servicio.ingresar_nino(sesion, datos.codigo, datos.nino_id, datos.avatar)
    if nino is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La clase no existe o el niño no pertenece a ella.",
        )
    request.session["nino_id"] = nino.id
    return NinoSalida.model_validate(nino)


@router.get("/api/yo", response_model=NinoSalida)
def obtener_yo(nino: NinoDep):
    """Devuelve la información del niño con sesión activa."""
    return NinoSalida.model_validate(nino)


@router.post("/api/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir(request: Request):
    """Cierra la sesión del niño."""
    request.session.pop("nino_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
