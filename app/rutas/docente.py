"""Rutas REST para autenticación y reportes del docente."""

from typing import List, Optional

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.esquemas import DocenteIngresoEntrada, DocenteSalida, FilaReporteSalida
from app.rutas.dependencias import DocenteDep, SesionDep
from app.servicios import docentes as servicio_docentes
from app.servicios import reporte as servicio_reporte

router = APIRouter(tags=["Docente"])


@router.post("/api/docente/ingreso", response_model=DocenteSalida)
def ingresar_docente(
    datos: DocenteIngresoEntrada, request: Request, sesion: SesionDep
):
    """Autentica al docente y guarda su identificador en la sesión."""
    docente = servicio_docentes.autenticar(sesion, datos.usuario, datos.contrasena)
    if docente is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )
    request.session["docente_id"] = docente.id
    return DocenteSalida(usuario=docente.usuario)


@router.post("/api/docente/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir_docente(request: Request):
    """Cierra la sesión del docente."""
    request.session.pop("docente_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/api/reporte", response_model=List[FilaReporteSalida])
def obtener_reporte_progreso(
    _docente: DocenteDep, sesion: SesionDep, alias: Optional[str] = None
):
    """Devuelve el reporte de progreso por niño, con filtro opcional por alias."""
    return servicio_reporte.obtener_reporte(sesion, alias)
