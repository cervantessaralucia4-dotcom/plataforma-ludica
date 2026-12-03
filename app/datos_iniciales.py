"""Carga inicial idempotente de contenido del curso Geografía de Colombia."""

import os

from sqlmodel import Session, select

from app.modelos import Actividad, Clase, Docente, Nino, Pregunta
from app.servicios.docentes import crear_docente

NINOS_INICIALES = [
    ("Jaguar Veloz", "jaguar"),
    ("Colibri Azul", "colibri"),
    ("Tortuga Sabia", "tortuga"),
]

ACTIVIDADES_INICIALES = [
    {
        "titulo": "Regiones naturales de Colombia",
        "descripcion": "Descubre las seis regiones naturales de Colombia y sus tradiciones.",
        "orden": 1,
        "preguntas": [
            {
                "enunciado": "¿Cuántas regiones naturales tiene Colombia?",
                "opciones": ["4 regiones", "6 regiones", "8 regiones"],
                "respuesta_correcta": "6 regiones",
            },
            {
                "enunciado": "¿En qué región de Colombia se baila el joropo?",
                "opciones": ["Orinoquía", "Andina", "Caribe", "Amazonía"],
                "respuesta_correcta": "Orinoquía",
            },
            {
                "enunciado": (
                    "¿Qué región natural está formada por las islas del mar Caribe"
                    " y del océano Pacífico?"
                ),
                "opciones": ["Región Insular", "Región Pacífica", "Región Amazonía"],
                "respuesta_correcta": "Región Insular",
            },
            {
                "enunciado": "¿Cuál es la región con más selva tropical en el sur de Colombia?",
                "opciones": ["Amazonía", "Caribe", "Orinoquía"],
                "respuesta_correcta": "Amazonía",
            },
            {
                "enunciado": (
                    "¿En qué región de Colombia se encuentran las tres cordilleras de los Andes?"
                ),
                "opciones": ["Región Andina", "Región Caribe", "Región Insular"],
                "respuesta_correcta": "Región Andina",
            },
        ],
    },
    {
        "titulo": "Departamentos y capitales",
        "descripcion": "Aprende a reconocer departamentos de Colombia y sus ciudades capitales.",
        "orden": 2,
        "preguntas": [
            {
                "enunciado": "¿Cuál es la capital de Colombia?",
                "opciones": ["Bogotá", "Medellín", "Cali", "Barranquilla"],
                "respuesta_correcta": "Bogotá",
            },
            {
                "enunciado": "¿Cuál es la capital del departamento de Bolívar?",
                "opciones": ["Cartagena de Indias", "Santa Marta", "Barranquilla"],
                "respuesta_correcta": "Cartagena de Indias",
            },
            {
                "enunciado": "¿De qué departamento es capital la ciudad de Medellín?",
                "opciones": ["Antioquia", "Cundinamarca", "Santander"],
                "respuesta_correcta": "Antioquia",
            },
            {
                "enunciado": "¿Cuál es la capital del departamento del Valle del Cauca?",
                "opciones": ["Cali", "Pereira", "Popayán", "Armenia"],
                "respuesta_correcta": "Cali",
            },
            {
                "enunciado": "¿Cuál es la capital del departamento del Atlántico?",
                "opciones": ["Barranquilla", "Montería", "Sincelejo"],
                "respuesta_correcta": "Barranquilla",
            },
        ],
    },
    {
        "titulo": "Paisajes, comidas y culturas",
        "descripcion": "Viaja por Colombia conociendo sus platos típicos, música y paisajes.",
        "orden": 3,
        "preguntas": [
            {
                "enunciado": (
                    "¿Qué plato típico con papas, pollo y guascas es tradicional"
                    " de Bogotá y la región Andina?"
                ),
                "opciones": ["Ajiaco", "Cazuela de mariscos", "Arroz con coco"],
                "respuesta_correcta": "Ajiaco",
            },
            {
                "enunciado": (
                    "¿En qué ciudad de la región Caribe se celebra"
                    " el famoso Carnaval de Barranquilla?"
                ),
                "opciones": ["Barranquilla", "Tunja", "Pasto"],
                "respuesta_correcta": "Barranquilla",
            },
            {
                "enunciado": "¿Qué océano baña la costa oeste de la región Pacífica colombiana?",
                "opciones": ["Océano Pacífico", "Océano Atlántico", "Océano Índico"],
                "respuesta_correcta": "Océano Pacífico",
            },
            {
                "enunciado": "¿Qué baile y ritmo tradicional nació en la costa Caribe de Colombia?",
                "opciones": ["Cumbia", "Joropo", "Bambuco"],
                "respuesta_correcta": "Cumbia",
            },
            {
                "enunciado": (
                    "¿Cuál es el río principal que recorre Colombia desde el sur"
                    " hasta desembocar en el mar Caribe?"
                ),
                "opciones": ["Río Magdalena", "Río Amazonas", "Río Orinoco"],
                "respuesta_correcta": "Río Magdalena",
            },
        ],
    },
]


def cargar_datos_iniciales(sesion: Session) -> None:
    """Inserta clase, niños y actividades iniciales solo si no existe ninguna clase."""
    if sesion.exec(select(Clase)).first() is not None:
        return

    clase = Clase(nombre="Exploradores de Colombia 4A", codigo="COL401")
    sesion.add(clase)
    sesion.flush()

    for alias, avatar in NINOS_INICIALES:
        sesion.add(Nino(alias=alias, avatar=avatar, clase_id=clase.id))

    for datos_actividad in ACTIVIDADES_INICIALES:
        actividad = Actividad(
            titulo=datos_actividad["titulo"],
            descripcion=datos_actividad["descripcion"],
            orden=datos_actividad["orden"],
        )
        sesion.add(actividad)
        sesion.flush()
        for datos_pregunta in datos_actividad["preguntas"]:
            sesion.add(
                Pregunta(
                    enunciado=datos_pregunta["enunciado"],
                    opciones=datos_pregunta["opciones"],
                    respuesta_correcta=datos_pregunta["respuesta_correcta"],
                    actividad_id=actividad.id,
                )
            )

    sesion.commit()


def cargar_docente_inicial(sesion: Session) -> None:
    """Crea el usuario docente inicial si DOCENTE_CONTRASENA existe y no hay docentes."""
    contrasena = os.getenv("DOCENTE_CONTRASENA", "").strip()
    if not contrasena:
        return
    if sesion.exec(select(Docente)).first() is not None:
        return
    crear_docente(sesion, "docente", contrasena)
