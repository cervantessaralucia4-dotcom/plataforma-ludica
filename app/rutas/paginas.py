"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated, Optional

from fastapi import APIRouter, Form, HTTPException, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.modelos import Docente, Nino
from app.rutas.dependencias import SesionDep
from app.servicios import actividades as servicio_actividades
from app.servicios import docentes as servicio_docentes
from app.servicios import mecanica
from app.servicios import ninos as servicio_ninos
from app.servicios import reporte as servicio_reporte

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


def _nino_en_sesion(request: Request, sesion: SesionDep) -> Optional[Nino]:
    """Devuelve el niño autenticado en la sesión o None si no existe."""
    nino_id = request.session.get("nino_id")
    if nino_id is None:
        return None
    nino = sesion.get(Nino, nino_id)
    if nino is None:
        request.session.pop("nino_id", None)
    return nino


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(
        request,
        "inicio.html",
        {
            "aprendiz": proyecto.APRENDIZ,
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "version": proyecto.VERSION,
        },
    )


@router.get("/entrar", response_class=HTMLResponse)
def pagina_entrar(request: Request, codigo: Optional[str] = None):
    """Muestra el formulario para escribir el código de clase o redirige si se envió."""
    if codigo is not None and codigo.strip():
        codigo_norm = servicio_ninos.normalizar_codigo(codigo)
        return RedirectResponse(
            url=f"/entrar/{codigo_norm}",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    return plantillas.TemplateResponse(
        request,
        "entrar.html",
        {"error": None, "codigo": ""},
    )


@router.post("/entrar")
def enviar_codigo_clase(codigo: Annotated[str, Form()]):
    """Redirige al formulario de alias y avatar con el código en mayúsculas."""
    codigo_norm = servicio_ninos.normalizar_codigo(codigo)
    if not codigo_norm:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    return RedirectResponse(
        url=f"/entrar/{codigo_norm}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def pagina_elegir_alias_avatar(request: Request, codigo: str, sesion: SesionDep):
    """Muestra los alias de la clase y los 6 avatares, o vuelve a /entrar con aviso."""
    codigo_norm = servicio_ninos.normalizar_codigo(codigo)
    ninos = servicio_ninos.listar_ninos_de_clase(sesion, codigo_norm)
    if ninos is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {
                "error": "No encontramos una clase con ese código. Verifica e intenta de nuevo.",
                "codigo": codigo_norm,
            },
        )
    return plantillas.TemplateResponse(
        request,
        "elegir_avatar.html",
        {
            "codigo": codigo_norm,
            "ninos": ninos,
            "avatares": servicio_ninos.AVATARES_VALIDOS,
            "error": None,
        },
    )


@router.post("/entrar/{codigo}")
def confirmar_ingreso_nino(
    request: Request,
    codigo: str,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[str, Form()],
    sesion: SesionDep,
):
    """Guarda el avatar, abre la sesión del niño y redirige a /juego."""
    codigo_norm = servicio_ninos.normalizar_codigo(codigo)
    try:
        nino = servicio_ninos.ingresar_nino(sesion, codigo_norm, nino_id, avatar)
    except ValueError:
        ninos = servicio_ninos.listar_ninos_de_clase(sesion, codigo_norm) or []
        return plantillas.TemplateResponse(
            request,
            "elegir_avatar.html",
            {
                "codigo": codigo_norm,
                "ninos": ninos,
                "avatares": servicio_ninos.AVATARES_VALIDOS,
                "error": "Elige uno de los 6 avatares disponibles.",
            },
        )
    if nino is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {
                "error": "El código de clase o el alias seleccionado no es válido.",
                "codigo": codigo_norm,
            },
        )
    request.session["nino_id"] = nino.id
    return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/juego", response_class=HTMLResponse)
def pagina_juego(request: Request, sesion: SesionDep):
    """Muestra la bienvenida al niño y la lista ordenada de actividades con su estado."""
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividades = servicio_actividades.listar_actividades(sesion)
    abiertos = set(mecanica.progreso(sesion, nino.id).get("niveles_abiertos", []))
    return plantillas.TemplateResponse(
        request,
        "juego.html",
        {
            "nino": nino,
            "actividades": actividades,
            "niveles_abiertos": abiertos,
        },
    )


@router.get("/juego/{actividad_id}", response_class=HTMLResponse)
def pagina_jugar_actividad(request: Request, actividad_id: int, sesion: SesionDep):
    """Muestra la pantalla interactiva si el nivel está abierto o redirige a /juego."""
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividad = servicio_actividades.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Actividad no encontrada")
    abiertos = set(mecanica.progreso(sesion, nino.id).get("niveles_abiertos", []))
    if actividad.orden not in abiertos:
        return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)
    return plantillas.TemplateResponse(
        request,
        "jugar.html",
        {
            "nino": nino,
            "actividad": actividad,
        },
    )


@router.post("/salir")
def salir_nino(request: Request):
    """Cierra la sesión del niño y redirige a la entrada."""
    request.session.pop("nino_id", None)
    return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)


def _docente_en_sesion(request: Request, sesion: SesionDep) -> Optional[Docente]:
    """Devuelve el docente autenticado en la sesión o None si no existe."""
    docente_id = request.session.get("docente_id")
    if docente_id is None:
        return None
    docente = sesion.get(Docente, docente_id)
    if docente is None:
        request.session.pop("docente_id", None)
    return docente


@router.get("/docente/ingreso", response_class=HTMLResponse)
def pagina_docente_ingreso(request: Request):
    """Muestra el formulario de ingreso del docente."""
    return plantillas.TemplateResponse(
        request,
        "docente_ingreso.html",
        {"error": None, "usuario": ""},
    )


@router.post("/docente/ingreso", response_class=HTMLResponse)
def enviar_docente_ingreso(
    request: Request,
    usuario: Annotated[str, Form()],
    contrasena: Annotated[str, Form()],
    sesion: SesionDep,
):
    """Valida credenciales del docente y redirige al reporte si son correctas."""
    docente = servicio_docentes.autenticar(sesion, usuario.strip(), contrasena)
    if docente is None:
        return plantillas.TemplateResponse(
            request,
            "docente_ingreso.html",
            {"error": "Usuario o contraseña incorrectos.", "usuario": usuario},
        )
    request.session["docente_id"] = docente.id
    return RedirectResponse(url="/docente/reporte", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/docente/reporte", response_class=HTMLResponse)
def pagina_docente_reporte(
    request: Request, sesion: SesionDep, alias: Optional[str] = None
):
    """Muestra la tabla de progreso de los niños para el docente autenticado."""
    docente = _docente_en_sesion(request, sesion)
    if docente is None:
        return RedirectResponse(url="/docente/ingreso", status_code=status.HTTP_303_SEE_OTHER)
    filas = servicio_reporte.obtener_reporte(sesion, alias)
    return plantillas.TemplateResponse(
        request,
        "reporte.html",
        {
            "docente": docente,
            "filas": filas,
            "alias": alias or "",
        },
    )


@router.post("/docente/salir")
def salir_docente_web(request: Request):
    """Cierra la sesión del docente y redirige a su pantalla de ingreso."""
    request.session.pop("docente_id", None)
    return RedirectResponse(url="/docente/ingreso", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
